import React, { useState } from 'react'
import {
  ChevronDown,
  ChevronUp,
  Cpu,
  ExternalLink,
  Star,
} from 'lucide-react'
import { CategoryBadge, ScoreBadge } from './CategoryBadge'

export function HeroCard({ paper, onToggleStar }) {
  const [expanded, setExpanded] = useState(false)

  const authorSummary =
    paper.authors && paper.authors.length > 0
      ? paper.authors.slice(0, 4).join(', ') +
        (paper.authors.length > 4 ? ' et al.' : '')
      : 'Authors unavailable'

  return (
    <article className="group rounded-2xl border border-slate-800/90 bg-obsidian-900/90 p-5 shadow-lg shadow-black/20 transition hover:border-slate-700">
      {/* Top Meta Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <ScoreBadge score={paper.significance_score} />
          <span className="rounded-md bg-slate-800/80 px-2 py-0.5 text-xs font-medium text-slate-300">
            {paper.source_journal}
          </span>
          {(paper.categories || []).map((cat) => (
            <CategoryBadge key={cat} category={cat} />
          ))}
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => onToggleStar(paper)}
            className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium transition ${
              paper.is_starred
                ? 'border-amber-400/50 bg-amber-500/15 text-amber-300'
                : 'border-slate-700/80 bg-obsidian-950/60 text-slate-400 hover:border-slate-600 hover:text-slate-200'
            }`}
            title={paper.is_starred ? 'Remove from Saved Archive' : 'Save paper'}
          >
            <Star
              className={`h-3.5 w-3.5 ${paper.is_starred ? 'fill-amber-400 text-amber-400' : ''}`}
            />
            {paper.is_starred ? 'Saved' : 'Save'}
          </button>

          <a
            href={paper.url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-700/80 bg-obsidian-950/60 px-2.5 py-1 text-xs font-medium text-slate-300 transition hover:border-sky-500/50 hover:text-sky-300"
          >
            Paper
            <ExternalLink className="h-3 w-3" />
          </a>
        </div>
      </div>

      {/* Punchy Headline */}
      <h3 className="mt-4 font-serif text-xl font-semibold leading-snug tracking-tight text-slate-50 sm:text-[22px]">
        {paper.headline || paper.title}
      </h3>

      {/* Original Title & Authors */}
      <p className="mt-1.5 text-xs text-slate-400">
        <span className="font-medium text-slate-300">{paper.title}</span>
        {' — '}
        <span>{authorSummary}</span>
      </p>

      {/* Executive Overview (DOE Office of Science / Management Level) */}
      {paper.executive_summary && (
        <div className="mt-4 rounded-xl border border-amber-500/25 bg-amber-500/[0.06] p-4">
          <div className="mb-1.5 font-mono text-[10px] font-semibold uppercase tracking-widest text-amber-300">
            Executive Overview · DOE Office of Science Briefing
          </div>
          <p className="text-sm leading-relaxed text-slate-100">
            {paper.executive_summary}
          </p>
        </div>
      )}

      {/* Why It Matters */}
      <div className="mt-3 rounded-xl border border-slate-800/80 bg-obsidian-950/60 p-4">
        <div className="mb-1.5 font-mono text-[10px] font-semibold uppercase tracking-widest text-sky-400">
          Why It Matters (Fusion Science Impact)
        </div>
        <p className="text-sm leading-relaxed text-slate-200">
          {paper.why_it_matters}
        </p>
      </div>

      {/* Codes / Devices + Deep Dive Toggle */}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-1.5">
          {paper.codes_or_devices && paper.codes_or_devices.length > 0 && (
            <>
              <Cpu className="mr-0.5 h-3.5 w-3.5 text-slate-500" />
              {paper.codes_or_devices.map((tag) => (
                <span
                  key={tag}
                  className="rounded border border-slate-700/80 bg-slate-900 px-2 py-0.5 font-mono text-[11px] text-cyan-300"
                >
                  {tag}
                </span>
              ))}
            </>
          )}
        </div>

        <button
          type="button"
          onClick={() => setExpanded((prev) => !prev)}
          className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-sky-400 transition hover:bg-sky-500/10"
        >
          {expanded ? 'Hide Technical Deep Dive' : 'Technical Deep Dive'}
          {expanded ? (
            <ChevronUp className="h-4 w-4" />
          ) : (
            <ChevronDown className="h-4 w-4" />
          )}
        </button>
      </div>

      {/* Expandable Technical Deep Dive Drawer */}
      {expanded && (
        <div className="mt-4 space-y-4 border-t border-slate-800 pt-4 text-sm">
          <div>
            <h4 className="mb-1.5 font-mono text-[10px] font-semibold uppercase tracking-widest text-slate-400">
              Technical Summary
            </h4>
            <p className="leading-relaxed text-slate-200">
              {paper.technical_summary}
            </p>
          </div>

          {paper.triage_stage1_rationale && (
            <div>
              <h4 className="mb-1 font-mono text-[10px] font-semibold uppercase tracking-widest text-slate-400">
                Editorial Screen ({paper.triage_stage1_tier || 'triaged'})
              </h4>
              <p className="text-xs leading-relaxed text-slate-300">
                {paper.triage_stage1_rationale}
              </p>
            </div>
          )}

          <div>
            <h4 className="mb-1.5 font-mono text-[10px] font-semibold uppercase tracking-widest text-slate-400">
              Original Abstract
            </h4>
            <p className="text-xs leading-relaxed text-slate-400">
              {paper.abstract}
            </p>
          </div>
        </div>
      )}
    </article>
  )
}
