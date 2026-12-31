"""Two-stage LLM triage & highlighting service using Google Gemini structured outputs."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass

from google import genai
from google.genai import types

from app.config import ALLOWED_CATEGORIES, get_settings
from app.ingestion import RawPaper
from app.schemas import PaperTriageOutput, Stage1ScreeningOutput

logger = logging.getLogger(__name__)

KNOWN_CODES_AND_DEVICES = [
    "NIMSTELL", "JOREK", "SPARC", "NSTX-U", "EAST", "ITER", "DESC", "SIMSOPT",
    "GENE-3D", "GENE", "CGYRO", "TGLF", "TGLF-SAT3", "DREAM", "XGC", "M3D-C1",
    "SOLPS-ITER", "W7-X", "DIII-D", "TCV", "JET", "ASDEX Upgrade", "KSTAR",
    "JT-60SA", "WEST", "MAST-U", "NCSX", "STELLOPT", "VMEC", "BOUT++", "GX",
    "GS2", "GYRO", "Gkeyll", "EPOCH", "OSIRIS", "WarpX", "Frontier",
]

STAGE1_SYSTEM_PROMPT = (
    "You are a senior nuclear fusion theory and plasma physics journal editor performing Stage 1 "
    "rapid triage. Distinguish genuine theoretical, algorithmic, or computational breakthroughs "
    "from routine parameter scans or minor engineering benchmarks. Be rigorous and selective."
)

STAGE2_SYSTEM_PROMPT = f"""You are the Chief Scientific Editor of "Fusion Pulse", a daily morning briefing for nuclear fusion theorists and computational plasma physicists.
Evaluate the paper and produce a strict JSON triage assessment.

Scoring Rubric for significance_score (integer 1-10):
- 9-10: Landmark theoretical, algorithmic, or computational breakthrough with major impact on fusion energy science (e.g., new first-principles mechanism, order-of-magnitude speedup with physics guarantees, novel reactor-relevant optimization or disruption mitigation).
- 8: High-significance advancement worthy of a morning briefing Hero Card highlight.
- 6-7: Solid, well-executed research contribution with clear value to a subfield.
- 4-5: Incremental parameter scan, routine code verification, or narrow study.
- 1-3: Peripheral to nuclear fusion / plasma theory or minimal novelty.

Rules:
- Set is_highlight = true if and only if significance_score >= 8.
- Choose 1 to 3 categories strictly from: {ALLOWED_CATEGORIES}.
- Extract any explicitly mentioned simulation codes or experimental facilities into codes_or_devices.
- Keep headline to 1 punchy sentence, executive_summary to 2-3 clear sentences for a non-specialist DOE Office of Science executive/program manager (broad scientific literacy across physical sciences, HPC, AI, and engineering, avoiding niche plasma-physics jargon or briefly translating it in plain terms), why_it_matters to 2-3 sentences explaining the fusion science impact, and technical_summary to one concise, information-dense paragraph for domain specialists.
"""


@dataclass
class TriageResult:
    stage1_tier: str
    stage1_rationale: str
    output: PaperTriageOutput
    triaged_by: str


def _heuristic_triage(paper: RawPaper) -> TriageResult:
    """Deterministic fallback triage for mock papers or when GEMINI_API_KEY is not configured."""
    if paper.mock_triage:
        mt = paper.mock_triage
        score = int(mt["significance_score"])
        out = PaperTriageOutput(
            significance_score=score,
            is_highlight=score >= 8,
            categories=mt["categories"],
            headline=mt["headline"],
            executive_summary=mt.get("executive_summary", mt["why_it_matters"]),
            why_it_matters=mt["why_it_matters"],
            technical_summary=mt["technical_summary"],
            codes_or_devices=mt.get("codes_or_devices", []),
        )
        return TriageResult(
            stage1_tier=mt.get("stage1_tier", "standard"),
            stage1_rationale=mt.get("stage1_rationale", "Curated demo briefing assessment."),
            output=out,
            triaged_by="mock-curator",
        )

    text = f"{paper.title} {paper.abstract}".lower()

    # Category classification by domain keywords
    category_keywords = {
        "AI/ML & Surrogates": ["neural", "machine learning", "surrogate", "deep learning", "operator", "reinforcement", "ai ", "ml "],
        "MHD & Stability": ["mhd", "ballooning", "tearing", "elm", "kink", "stability", "alfven", "reconnection"],
        "Transport & Turbulence": ["turbulence", "gyrokinetic", "transport", "itg", "tem", "etg", "flux", "pedestal", "scrape-off", "divertor"],
        "Stellarator Optimization": ["stellarator", "quasisymmetr", "quasi-axisymmetr", "omnigen", "coil", "w7-x", "simsopt", "desc"],
        "Disruptions & Runaway Electrons": ["disruption", "runaway", "shattered pellet", "spi", "avalanche", "thermal quench", "mitigation"],
        "Exascale & Digital Twins": ["exascale", "digital twin", "gpu", "whole-device", "frontier", "strong-scaling", "coupled"],
        "Novel Theory & Methods": ["symplectic", "variational", "analytical", "dispersion", "adjoint", "differentiable", "asymptotic", "first-principles"],
    }
    matched_categories = [
        cat for cat, kws in category_keywords.items() if any(kw in text for kw in kws)
    ]
    if not matched_categories:
        matched_categories = ["Novel Theory & Methods"]
    matched_categories = matched_categories[:3]

    # Detect codes & devices
    full_text = f"{paper.title} {paper.abstract}"
    found_codes = [
        code for code in KNOWN_CODES_AND_DEVICES
        if re.search(rf"\b{re.escape(code)}\b", full_text, re.IGNORECASE)
    ]

    # Estimate significance
    breakthrough_signals = ["breakthrough", "first-principles", "exascale", "differentiable", "self-consistent", "neural operator", "novel", "real-time", "suppress", "order-of-magnitude"]
    incremental_signals = ["parameter scan", "sensitivity", "benchmark", "parametric scan", "preliminary"]
    score = 6
    score += min(3, sum(1 for s in breakthrough_signals if s in text))
    score -= min(2, sum(1 for s in incremental_signals if s in text))
    score = max(1, min(10, score))

    tier = "breakthrough_candidate" if score >= 8 else ("incremental" if score <= 5 else "standard")

    first_sentence = paper.abstract.split(". ")[0].strip().rstrip(".")
    headline = f"{paper.title.rstrip('.')}."
    executive_summary = (
        f"This {paper.source_journal} study advances {', '.join(matched_categories).lower()} "
        f"in support of predictive magnetic-confinement fusion modeling and reactor design. "
        f"At a programmatic level, it strengthens scientific foundations relevant to DOE Office of Science "
        f"fusion energy and computational science priorities."
    )
    why_it_matters = (
        f"Published in {paper.source_journal}, this study contributes to {', '.join(matched_categories).lower()} "
        f"with relevance to magnetic confinement fusion modeling and theory. "
        f"Configure GEMINI_API_KEY in .env to enable full two-stage Gemini scientific synthesis."
    )
    technical_summary = (
        paper.abstract[:520] + ("..." if len(paper.abstract) > 520 else "")
        if paper.abstract
        else f"{first_sentence}."
    )

    out = PaperTriageOutput(
        significance_score=score,
        is_highlight=score >= 8,
        categories=matched_categories,
        headline=headline,
        executive_summary=executive_summary,
        why_it_matters=why_it_matters,
        technical_summary=technical_summary,
        codes_or_devices=found_codes,
    )
    return TriageResult(
        stage1_tier=tier,
        stage1_rationale="Local heuristic triage (GEMINI_API_KEY not configured).",
        output=out,
        triaged_by="heuristic-fallback",
    )


class GeminiTriageService:
    """Two-stage Gemini structured-output triage pipeline."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: genai.Client | None = None
        if self.settings.gemini_api_key:
            self._client = genai.Client(api_key=self.settings.gemini_api_key)

    @property
    def is_live_enabled(self) -> bool:
        return self._client is not None

    def triage_paper(self, paper: RawPaper, force_mock: bool = False) -> TriageResult:
        if force_mock or not self._client:
            return _heuristic_triage(paper)

        paper_context = (
            f"Journal/Source: {paper.source_journal}\n"
            f"Title: {paper.title}\n"
            f"Authors: {', '.join(paper.authors[:10])}\n"
            f"Abstract:\n{paper.abstract}"
        )

        try:
            # Stage 1: Rapid breakthrough & relevance screen
            stage1_resp = self._client.models.generate_content(
                model=self.settings.gemini_fast_model,
                contents=f"Screen this plasma physics / fusion paper:\n\n{paper_context}",
                config=types.GenerateContentConfig(
                    system_instruction=STAGE1_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=Stage1ScreeningOutput,
                    temperature=0.1,
                ),
            )
            stage1 = Stage1ScreeningOutput.model_validate_json(stage1_resp.text)

            # Stage 2: Deep structured triage & editorial synthesis
            stage2_prompt = (
                f"{paper_context}\n\n"
                f"Stage 1 Editorial Screen:\n"
                f"- Relevant to fusion/plasma theory: {stage1.is_relevant_fusion_plasma}\n"
                f"- Preliminary novelty tier: {stage1.novelty_tier}\n"
                f"- Rationale: {stage1.rationale}\n\n"
                f"Produce the final Stage 2 structured triage JSON."
            )
            stage2_resp = self._client.models.generate_content(
                model=self.settings.gemini_model,
                contents=stage2_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=STAGE2_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=PaperTriageOutput,
                    temperature=0.2,
                ),
            )
            stage2 = PaperTriageOutput.model_validate_json(stage2_resp.text)
            # Enforce strict threshold consistency
            stage2.is_highlight = stage2.significance_score >= 8

            return TriageResult(
                stage1_tier=stage1.novelty_tier,
                stage1_rationale=stage1.rationale,
                output=stage2,
                triaged_by=self.settings.gemini_model,
            )
        except Exception as exc:
            logger.error("Gemini triage failed for '%s': %s. Falling back to heuristic triage.", paper.title, exc)
            fallback = _heuristic_triage(paper)
            fallback.triaged_by = "heuristic-error-fallback"
            return fallback
