from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Paper(Base):
    __tablename__ = "papers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    canonical_id: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    doi: Mapped[Optional[str]] = mapped_column(String(255), index=True, nullable=True)
    arxiv_id: Mapped[Optional[str]] = mapped_column(String(128), index=True, nullable=True)

    title: Mapped[str] = mapped_column(Text, nullable=False)
    authors: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    abstract: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_journal: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)

    # Briefing date (YYYY-MM-DD) for daily morning briefing grouping
    briefing_date: Mapped[str] = mapped_column(String(10), index=True, nullable=False)

    # Two-stage LLM triage fields
    triage_stage1_tier: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    triage_stage1_rationale: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    significance_score: Mapped[int] = mapped_column(Integer, default=5, index=True, nullable=False)
    is_highlight: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    categories: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    headline: Mapped[str] = mapped_column(Text, default="", nullable=False)
    executive_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    why_it_matters: Mapped[str] = mapped_column(Text, default="", nullable=False)
    technical_summary: Mapped[str] = mapped_column(Text, default="", nullable=False)
    codes_or_devices: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    triaged_by: Mapped[str] = mapped_column(String(64), default="pending", nullable=False)

    # User archive & personal notes
    is_starred: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="running", nullable=False)
    mode: Mapped[str] = mapped_column(String(32), default="live", nullable=False)
    briefing_date: Mapped[str] = mapped_column(String(10), nullable=False)
    current_step: Mapped[str] = mapped_column(String(255), default="Initializing", nullable=False)

    fetched_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    new_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    triaged_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    highlights_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    source_stats: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
