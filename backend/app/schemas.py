from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.config import ALLOWED_CATEGORIES


AllowedCategory = Literal[
    "AI/ML & Surrogates",
    "MHD & Stability",
    "Transport & Turbulence",
    "Stellarator Optimization",
    "Disruptions & Runaway Electrons",
    "Exascale & Digital Twins",
    "Novel Theory & Methods",
]


class Stage1ScreeningOutput(BaseModel):
    """Stage 1 fast relevance and breakthrough-potential screen."""
    is_relevant_fusion_plasma: bool = Field(
        description="True if the paper is relevant to nuclear fusion theory, plasma physics, or fusion computation."
    )
    novelty_tier: Literal["breakthrough_candidate", "standard", "incremental"] = Field(
        description="Preliminary novelty tier distinguishing genuine theoretical/algorithmic/computational breakthroughs from routine parameter scans."
    )
    rationale: str = Field(
        description="1-2 sentence rationale for the preliminary novelty assessment."
    )


class PaperTriageOutput(BaseModel):
    """Strict Stage 2 JSON schema returned by Gemini."""
    significance_score: int = Field(
        ge=1,
        le=10,
        description="Integer 1-10 weighing genuine theoretical, algorithmic, or computational breakthroughs higher than incremental parameter scans.",
    )
    is_highlight: bool = Field(
        description="True if significance_score >= 8, otherwise False."
    )
    categories: list[AllowedCategory] = Field(
        min_length=1,
        max_length=3,
        description="1 to 3 relevant categories from the allowed list.",
    )
    headline: str = Field(
        description="Punchy 1-sentence summary of the advancement."
    )
    executive_summary: str = Field(
        description=(
            "2-3 clear, jargon-free sentences written for a non-specialist DOE Office of Science "
            "program manager or executive with broad scientific literacy across physics, computing, "
            "and engineering. Explains the core advancement, the bottleneck overcome, and its "
            "strategic relevance without assuming plasma-physics specialization."
        )
    )
    why_it_matters: str = Field(
        description="2-3 sentences explaining the broader impact on fusion energy science."
    )
    technical_summary: str = Field(
        description="Concise paragraph covering methodology, codes/models used, and key findings."
    )
    codes_or_devices: list[str] = Field(
        default_factory=list,
        description="Mentioned simulation codes or experimental facilities (e.g., NIMSTELL, JOREK, SPARC, NSTX-U, EAST).",
    )

    @field_validator("categories", mode="before")
    @classmethod
    def filter_valid_categories(cls, v):
        if not isinstance(v, list):
            return ["Novel Theory & Methods"]
        valid = [c for c in v if c in ALLOWED_CATEGORIES]
        return valid or ["Novel Theory & Methods"]


class PaperResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    canonical_id: str
    doi: Optional[str] = None
    arxiv_id: Optional[str] = None
    title: str
    authors: list[str]
    abstract: str
    source_journal: str
    published_at: datetime
    url: str
    briefing_date: str

    triage_stage1_tier: Optional[str] = None
    triage_stage1_rationale: Optional[str] = None
    significance_score: int
    is_highlight: bool
    categories: list[str]
    headline: str
    executive_summary: str = ""
    why_it_matters: str
    technical_summary: str
    codes_or_devices: list[str]
    triaged_by: str

    is_starred: bool
    notes: str
    created_at: datetime
    updated_at: datetime


class PaperUpdateRequest(BaseModel):
    is_starred: Optional[bool] = None
    notes: Optional[str] = None


class BriefingResponse(BaseModel):
    briefing_date: str
    available_dates: list[str]
    highlights: list[PaperResponse]
    field_scan: list[PaperResponse]
    highlights_fallback_used: bool = False
    total_count: int
    journal_counts: dict[str, int]
    category_counts: dict[str, int]


class IngestRequest(BaseModel):
    mode: Literal["live", "mock"] = "live"
    briefing_date: Optional[str] = None
    lookback_hours: Optional[int] = None


class IngestionRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    started_at: datetime
    completed_at: Optional[datetime] = None
    status: str
    mode: str
    briefing_date: str
    current_step: str
    fetched_count: int
    new_count: int
    triaged_count: int
    highlights_count: int
    source_stats: dict
    error_message: Optional[str] = None
