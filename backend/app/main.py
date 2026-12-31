"""FastAPI entrypoint for Fusion Pulse."""

from __future__ import annotations

import base64
import logging
import secrets
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import desc, distinct, func, select
from sqlalchemy.orm import Session

from app.config import ALLOWED_CATEGORIES, get_settings
from app.database import get_db, init_db
from app.models import IngestionRun, Paper
from app.pdf_export import generate_briefing_pdf
from app.pipeline import create_and_start_run, today_iso_date
from app.scheduler import get_next_run_iso, start_scheduler, stop_scheduler
from app.schemas import (
    BriefingResponse,
    IngestRequest,
    IngestionRunResponse,
    PaperResponse,
    PaperUpdateRequest,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="Fusion Pulse API",
    description="Daily nuclear fusion theory & plasma physics paper ingestion, Gemini triage, and morning briefing.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def basic_auth_middleware(request: Request, call_next):
    """Protect the entire app (UI + API) with HTTP Basic Auth when APP_PASSWORD is set.
    Leaves /api/health open for cloud platform health checks (e.g., Render).
    """
    settings = get_settings()
    if not settings.app_password or request.url.path == "/api/health":
        return await call_next(request)

    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Basic "):
        try:
            decoded = base64.b64decode(auth_header[6:].strip()).decode("utf-8")
            username, _, password = decoded.partition(":")
            user_ok = secrets.compare_digest(username.encode("utf-8"), settings.app_username.encode("utf-8"))
            pass_ok = secrets.compare_digest(password.encode("utf-8"), settings.app_password.encode("utf-8"))
            if user_ok and pass_ok:
                return await call_next(request)
        except Exception:
            pass

    return PlainTextResponse(
        content="Authentication required",
        status_code=401,
        headers={"WWW-Authenticate": 'Basic realm="Fusion Pulse"'},
    )


def _get_available_dates(db: Session) -> list[str]:
    rows = db.execute(
        select(distinct(Paper.briefing_date)).order_by(desc(Paper.briefing_date))
    ).scalars().all()
    return list(rows)


def _build_briefing_response(db: Session, briefing_date: str) -> BriefingResponse:
    papers = (
        db.execute(
            select(Paper)
            .where(Paper.briefing_date == briefing_date)
            .order_by(desc(Paper.significance_score), desc(Paper.published_at))
        )
        .scalars()
        .all()
    )

    highlights = [p for p in papers if p.is_highlight]
    fallback_used = False
    if not highlights and papers:
        highlights = papers[: min(3, len(papers))]
        fallback_used = True

    highlight_ids = {p.id for p in highlights}
    field_scan = [p for p in papers if p.id not in highlight_ids]

    journal_counts = Counter(p.source_journal for p in papers)
    category_counts: Counter[str] = Counter()
    for p in papers:
        for cat in p.categories or []:
            category_counts[cat] += 1

    return BriefingResponse(
        briefing_date=briefing_date,
        available_dates=_get_available_dates(db),
        highlights=[PaperResponse.model_validate(p) for p in highlights],
        field_scan=[PaperResponse.model_validate(p) for p in field_scan],
        highlights_fallback_used=fallback_used,
        total_count=len(papers),
        journal_counts=dict(journal_counts),
        category_counts=dict(category_counts),
    )


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    total_papers = db.execute(select(func.count(Paper.id))).scalar_one()
    saved_papers = db.execute(
        select(func.count(Paper.id)).where(Paper.is_starred.is_(True))
    ).scalar_one()
    return {
        "status": "ok",
        "gemini_configured": bool(settings.gemini_api_key),
        "gemini_model": settings.gemini_model,
        "mock_mode_default": settings.mock_mode,
        "next_scheduled_run": get_next_run_iso(),
        "total_papers": total_papers,
        "saved_papers": saved_papers,
        "allowed_categories": ALLOWED_CATEGORIES,
    }


@app.post("/api/ingest", response_model=IngestionRunResponse)
def trigger_ingestion(payload: IngestRequest | None = None, db: Session = Depends(get_db)):
    settings = get_settings()
    req = payload or IngestRequest(mode="mock" if settings.mock_mode else "live")
    run = create_and_start_run(
        db=db,
        mode=req.mode,
        briefing_date=req.briefing_date,
        lookback_hours=req.lookback_hours,
        run_sync=False,
    )
    return IngestionRunResponse.model_validate(run)


@app.get("/api/ingest/latest", response_model=IngestionRunResponse | None)
def get_latest_ingestion_run(db: Session = Depends(get_db)):
    run = db.execute(
        select(IngestionRun).order_by(desc(IngestionRun.id)).limit(1)
    ).scalar_one_or_none()
    if not run:
        return None
    return IngestionRunResponse.model_validate(run)


@app.get("/api/ingest/status/{run_id}", response_model=IngestionRunResponse)
def get_ingestion_status(run_id: int, db: Session = Depends(get_db)):
    run = db.get(IngestionRun, run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Ingestion run not found")
    return IngestionRunResponse.model_validate(run)


@app.get("/api/briefings/dates")
def list_briefing_dates(db: Session = Depends(get_db)):
    return {"dates": _get_available_dates(db)}


@app.get("/api/briefings/latest", response_model=BriefingResponse)
def get_latest_briefing(db: Session = Depends(get_db)):
    dates = _get_available_dates(db)
    target_date = dates[0] if dates else today_iso_date()
    return _build_briefing_response(db, target_date)


@app.get("/api/briefings/{briefing_date}", response_model=BriefingResponse)
def get_briefing_by_date(briefing_date: str, db: Session = Depends(get_db)):
    return _build_briefing_response(db, briefing_date)


@app.get("/api/briefings/{briefing_date}/pdf")
def export_briefing_pdf(briefing_date: str, db: Session = Depends(get_db)):
    papers = (
        db.execute(
            select(Paper)
            .where(Paper.briefing_date == briefing_date)
            .order_by(desc(Paper.significance_score), desc(Paper.published_at))
        )
        .scalars()
        .all()
    )
    if not papers:
        raise HTTPException(status_code=404, detail=f"No papers found for briefing date {briefing_date}")

    highlights = [p for p in papers if p.is_highlight]
    fallback_used = False
    if not highlights:
        highlights = papers[: min(3, len(papers))]
        fallback_used = True
    highlight_ids = {p.id for p in highlights}
    field_scan = [p for p in papers if p.id not in highlight_ids]

    pdf_bytes = generate_briefing_pdf(
        briefing_date=briefing_date,
        highlights=highlights,
        field_scan=field_scan,
        highlights_fallback_used=fallback_used,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="fusion-pulse-{briefing_date}.pdf"'
        },
    )


@app.get("/api/papers/saved", response_model=list[PaperResponse])
def list_saved_papers(db: Session = Depends(get_db)):
    papers = (
        db.execute(
            select(Paper)
            .where(Paper.is_starred.is_(True))
            .order_by(desc(Paper.updated_at))
        )
        .scalars()
        .all()
    )
    return [PaperResponse.model_validate(p) for p in papers]


@app.patch("/api/papers/{paper_id}", response_model=PaperResponse)
def update_paper(paper_id: int, payload: PaperUpdateRequest, db: Session = Depends(get_db)):
    paper = db.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    if payload.is_starred is not None:
        paper.is_starred = payload.is_starred
    if payload.notes is not None:
        paper.notes = payload.notes
    db.commit()
    db.refresh(paper)
    return PaperResponse.model_validate(paper)


# Serve built React SPA if present
_static_path = Path(get_settings().static_dir)
if _static_path.is_dir():
    assets_dir = _static_path / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = _static_path / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(_static_path / "index.html"))
