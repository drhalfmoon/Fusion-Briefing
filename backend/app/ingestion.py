"""Paper ingestion from arXiv (physics.plasm-ph) and fusion/plasma journal RSS feeds."""

from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

import arxiv
import feedparser
import httpx
from dateutil import parser as date_parser

from app.config import DEFAULT_RSS_FEEDS, get_settings
from app.seed_data import get_seed_papers

logger = logging.getLogger(__name__)

DOI_REGEX = re.compile(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)")
ARXIV_ID_REGEX = re.compile(r"(\d{4}\.\d{4,5})(?:v\d+)?")
TAG_REGEX = re.compile(r"<[^>]+>")


@dataclass
class RawPaper:
    canonical_id: str
    doi: str | None
    arxiv_id: str | None
    title: str
    authors: list[str]
    abstract: str
    source_journal: str
    published_at: datetime
    url: str
    mock_triage: dict[str, Any] | None = field(default=None, repr=False)


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    unescaped = html.unescape(text)
    stripped = TAG_REGEX.sub(" ", unescaped)
    return re.sub(r"\s+", " ", stripped).strip()


def normalize_doi(raw_doi: str | None) -> str | None:
    if not raw_doi:
        return None
    match = DOI_REGEX.search(raw_doi.strip())
    if not match:
        return None
    return match.group(1).rstrip(".,;)").lower()


def normalize_arxiv_id(raw_id: str | None) -> str | None:
    if not raw_id:
        return None
    match = ARXIV_ID_REGEX.search(raw_id.strip())
    if not match:
        return None
    return match.group(1)


def make_canonical_id(doi: str | None, arxiv_id: str | None, url: str, title: str) -> str:
    if doi:
        return f"doi:{doi}"
    if arxiv_id:
        return f"arxiv:{arxiv_id}"
    slug = re.sub(r"[^a-z0-9]+", "-", (url or title).lower()).strip("-")[:120]
    return f"url:{slug}"


def parse_entry_datetime(entry: Any) -> datetime | None:
    for attr in ("published_parsed", "updated_parsed"):
        struct = entry.get(attr)
        if struct:
            try:
                return datetime(*struct[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    for attr in ("published", "updated", "dc_date", "prism_publicationdate"):
        raw = entry.get(attr)
        if raw:
            try:
                dt = date_parser.parse(str(raw))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass
    return None


def fetch_arxiv_papers(lookback_hours: int = 48, max_results: int = 40) -> tuple[list[RawPaper], dict[str, Any]]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    papers: list[RawPaper] = []
    stats: dict[str, Any] = {"source": "arXiv (physics.plasm-ph)", "fetched": 0, "error": None}

    try:
        client = arxiv.Client(page_size=min(max_results, 50), delay_seconds=1.0, num_retries=2)
        search = arxiv.Search(
            query="cat:physics.plasm-ph",
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )
        for result in client.results(search):
            published = result.published
            if published.tzinfo is None:
                published = published.replace(tzinfo=timezone.utc)
            if published < cutoff:
                continue

            arxiv_id = normalize_arxiv_id(result.get_short_id())
            doi = normalize_doi(result.doi)
            canonical_id = make_canonical_id(doi, arxiv_id, result.entry_id, result.title)

            papers.append(
                RawPaper(
                    canonical_id=canonical_id,
                    doi=doi,
                    arxiv_id=arxiv_id,
                    title=clean_text(result.title),
                    authors=[clean_text(a.name) for a in result.authors],
                    abstract=clean_text(result.summary),
                    source_journal="arXiv (physics.plasm-ph)",
                    published_at=published.astimezone(timezone.utc),
                    url=result.entry_id,
                )
            )
        stats["fetched"] = len(papers)
    except Exception as exc:
        logger.warning("arXiv ingestion failed: %s", exc)
        stats["error"] = str(exc)

    return papers, stats


def fetch_rss_feed(journal_name: str, feed_url: str, lookback_hours: int = 48) -> tuple[list[RawPaper], dict[str, Any]]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    papers: list[RawPaper] = []
    stats: dict[str, Any] = {"source": journal_name, "url": feed_url, "fetched": 0, "error": None}

    headers = {
        "User-Agent": "FusionPulse/1.0 (+https://github.com/fusion-pulse; academic-reader)",
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
    }

    try:
        with httpx.Client(timeout=20.0, follow_redirects=True, headers=headers) as client:
            resp = client.get(feed_url)
            resp.raise_for_status()
            parsed = feedparser.parse(resp.text)

        now = datetime.now(timezone.utc)
        for entry in parsed.entries:
            published_at = parse_entry_datetime(entry) or now
            if published_at < cutoff:
                continue

            title = clean_text(entry.get("title"))
            if not title:
                continue

            link = entry.get("link") or ""
            doi = (
                normalize_doi(entry.get("prism_doi"))
                or normalize_doi(entry.get("dc_identifier"))
                or normalize_doi(entry.get("id"))
                or normalize_doi(link)
            )
            arxiv_id = normalize_arxiv_id(link) or normalize_arxiv_id(entry.get("id"))

            authors: list[str] = []
            if entry.get("authors"):
                authors = [clean_text(a.get("name")) for a in entry.get("authors") if a.get("name")]
            elif entry.get("author"):
                authors = [clean_text(a) for a in re.split(r";|,(?=\s*[A-Z])", entry.get("author")) if clean_text(a)]

            raw_abstract = (
                entry.get("summary")
                or entry.get("description")
                or (entry.get("content", [{}])[0].get("value") if entry.get("content") else "")
            )
            abstract = clean_text(raw_abstract)
            canonical_id = make_canonical_id(doi, arxiv_id, link, title)

            papers.append(
                RawPaper(
                    canonical_id=canonical_id,
                    doi=doi,
                    arxiv_id=arxiv_id,
                    title=title,
                    authors=authors or ["Authors not listed in RSS"],
                    abstract=abstract or "Abstract not provided in publisher RSS feed.",
                    source_journal=journal_name,
                    published_at=published_at,
                    url=link or (f"https://doi.org/{doi}" if doi else feed_url),
                )
            )
        stats["fetched"] = len(papers)
    except Exception as exc:
        logger.warning("RSS ingestion failed for %s (%s): %s", journal_name, feed_url, exc)
        stats["error"] = str(exc)

    return papers, stats


def fetch_all_sources(
    mode: str = "live",
    lookback_hours: int | None = None,
) -> tuple[list[RawPaper], dict[str, Any]]:
    settings = get_settings()
    window = lookback_hours if lookback_hours is not None else settings.lookback_hours

    if mode == "mock":
        seed_items = get_seed_papers()
        papers = [
            RawPaper(
                canonical_id=item["canonical_id"],
                doi=item["doi"],
                arxiv_id=item["arxiv_id"],
                title=item["title"],
                authors=item["authors"],
                abstract=item["abstract"],
                source_journal=item["source_journal"],
                published_at=item["published_at"],
                url=item["url"],
                mock_triage=item.get("mock_triage"),
            )
            for item in seed_items
        ]
        source_counts: dict[str, dict[str, Any]] = {}
        for p in papers:
            entry = source_counts.setdefault(p.source_journal, {"fetched": 0, "error": None})
            entry["fetched"] += 1
        return papers, source_counts

    all_papers: list[RawPaper] = []
    source_stats: dict[str, Any] = {}

    arxiv_papers, arxiv_stat = fetch_arxiv_papers(
        lookback_hours=window,
        max_results=settings.arxiv_max_results,
    )
    all_papers.extend(arxiv_papers)
    source_stats["arXiv (physics.plasm-ph)"] = {
        "fetched": arxiv_stat["fetched"],
        "error": arxiv_stat["error"],
    }

    for journal_name, feed_url in DEFAULT_RSS_FEEDS.items():
        rss_papers, rss_stat = fetch_rss_feed(journal_name, feed_url, lookback_hours=window)
        all_papers.extend(rss_papers)
        source_stats[journal_name] = {
            "fetched": rss_stat["fetched"],
            "error": rss_stat["error"],
        }

    # In-batch deduplication by canonical_id
    deduped: dict[str, RawPaper] = {}
    for paper in all_papers:
        if paper.canonical_id not in deduped:
            deduped[paper.canonical_id] = paper

    return list(deduped.values()), source_stats
