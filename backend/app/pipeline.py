"""Orchestrates ingestion, deduplication, two-stage LLM triage, and DB persistence."""

from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.ingestion import RawPaper, fetch_all_sources
from app.models import IngestionRun, Paper
from app.triage import GeminiTriageService

logger = logging.getLogger(__name__)

_pipeline_lock = threading.Lock()


def today_iso_date() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _paper_exists(db: Session, raw: RawPaper) -> bool:
    conditions = [Paper.canonical_id == raw.canonical_id]
    if raw.doi:
        conditions.append(Paper.doi == raw.doi)
    if raw.arxiv_id:
        conditions.append(Paper.arxiv_id == raw.arxiv_id)
    stmt = select(Paper.id).where(or_(*conditions)).limit(1)
    return db.execute(stmt).scalar_one_or_none() is not None


def execute_ingestion_run(
    run_id: int,
    mode: str = "live",
    briefing_date: str | None = None,
    lookback_hours: int | None = None,
) -> None:
    """Runs ingestion and two-stage triage in a background thread, updating IngestionRun live."""
    target_date = briefing_date or today_iso_date()

    if not _pipeline_lock.acquire(blocking=False):
        with SessionLocal() as db:
            run = db.get(IngestionRun, run_id)
            if run:
                run.status = "failed"
                run.current_step = "Another briefing run is already in progress."
                run.error_message = "Concurrent run prevented."
                run.completed_at = datetime.now(timezone.utc)
                db.commit()
        return

    try:
        with SessionLocal() as db:
            run = db.get(IngestionRun, run_id)
            if not run:
                return

            run.current_step = (
                "Loading demo fusion & plasma physics papers..."
                if mode == "mock"
                else "Fetching papers from arXiv & journal RSS feeds..."
            )
            db.commit()

            raw_papers, source_stats = fetch_all_sources(mode=mode, lookback_hours=lookback_hours)
            run.fetched_count = len(raw_papers)
            run.source_stats = source_stats
            run.current_step = f"Fetched {len(raw_papers)} papers. Deduplicating against SQLite archive..."
            db.commit()

            new_papers = [p for p in raw_papers if not _paper_exists(db, p)]
            run.new_count = len(new_papers)

            if not new_papers:
                run.status = "completed"
                run.current_step = (
                    f"Done — all {len(raw_papers)} fetched papers are already in your archive."
                    if raw_papers
                    else "Done — no new papers found in the lookback window."
                )
                run.completed_at = datetime.now(timezone.utc)
                db.commit()
                return

            triage_service = GeminiTriageService()
            use_mock_triage = mode == "mock" or not triage_service.is_live_enabled
            triage_label = (
                "mock/heuristic triage" if use_mock_triage else f"two-stage Gemini ({triage_service.settings.gemini_model})"
            )

            triaged = 0
            highlights = 0
            for idx, raw in enumerate(new_papers, start=1):
                run.current_step = f"Triaging paper {idx}/{len(new_papers)} via {triage_label}: {raw.title[:60]}..."
                db.commit()

                result = triage_service.triage_paper(raw, force_mock=(mode == "mock"))
                out = result.output

                paper_row = Paper(
                    canonical_id=raw.canonical_id,
                    doi=raw.doi,
                    arxiv_id=raw.arxiv_id,
                    title=raw.title,
                    authors=raw.authors,
                    abstract=raw.abstract,
                    source_journal=raw.source_journal,
                    published_at=raw.published_at,
                    url=raw.url,
                    briefing_date=target_date,
                    triage_stage1_tier=result.stage1_tier,
                    triage_stage1_rationale=result.stage1_rationale,
                    significance_score=out.significance_score,
                    is_highlight=out.is_highlight,
                    categories=list(out.categories),
                    headline=out.headline,
                    executive_summary=out.executive_summary,
                    why_it_matters=out.why_it_matters,
                    technical_summary=out.technical_summary,
                    codes_or_devices=list(out.codes_or_devices),
                    triaged_by=result.triaged_by,
                )
                db.add(paper_row)
                db.commit()

                triaged += 1
                if out.is_highlight:
                    highlights += 1
                run.triaged_count = triaged
                run.highlights_count = highlights
                db.commit()

            run.status = "completed"
            run.current_step = f"Briefing ready — {triaged} new papers triaged ({highlights} highlights)."
            run.completed_at = datetime.now(timezone.utc)
            db.commit()

    except Exception as exc:
        logger.exception("Ingestion run %s failed: %s", run_id, exc)
        with SessionLocal() as db:
            run = db.get(IngestionRun, run_id)
            if run:
                run.status = "failed"
                run.current_step = "Pipeline failed"
                run.error_message = str(exc)
                run.completed_at = datetime.now(timezone.utc)
                db.commit()
    finally:
        _pipeline_lock.release()


def create_and_start_run(
    db: Session,
    mode: str = "live",
    briefing_date: str | None = None,
    lookback_hours: int | None = None,
    run_sync: bool = False,
) -> IngestionRun:
    target_date = briefing_date or today_iso_date()
    run = IngestionRun(
        mode=mode,
        briefing_date=target_date,
        status="running",
        current_step="Queued briefing run...",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    if run_sync:
        execute_ingestion_run(run.id, mode=mode, briefing_date=target_date, lookback_hours=lookback_hours)
        db.refresh(run)
    else:
        thread = threading.Thread(
            target=execute_ingestion_run,
            args=(run.id, mode, target_date, lookback_hours),
            daemon=True,
        )
        thread.start()

    return run
