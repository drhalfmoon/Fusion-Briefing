import React, { useMemo, useState } from 'react'
import {
  ChevronDown,
  ChevronRight,
  ExternalLink,
  Search,
  Star,
} from 'lucide-react'
import { CategoryBadge, ScoreBadge } from './CategoryBadge'

const ALL_CATEGORIES = [
  'AI/ML & Surrogates',
  'MHD & Stability',
  'Transport & Turbulence',
  'Stellarator Optimization',
  'Disruptions & Runaway Electrons',
  'Exascale & Digital Twins',
  'Novel Theory & Methods',
]

export function FieldScanList({ papers, onToggleStar }) {
  const [query, setQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('ALL')
  const [selectedJournal, setSelectedJournal] = useState('ALL')
  const [expandedIds, setExpandedIds] = useState(() => new Set())

  const journals = useMemo(() => {
    const set = new Set(papers.map((p) => p.source_journal))
    return Array.from(set).sort()
  }, [papers])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return papers.filter((p) => {
      if (selectedCategory !== 'ALL' && !(p.categories || []).includes(selectedCategory)) {
        return false
      }
      if (selectedJournal !== 'ALL' && p.source_journal !== selectedJournal) {
        return false
      }
      if (!q) return true
      const haystack = [
        p.title,
        p.headline,
        p.executive_summary,
        p.abstract,
        p.source_journal,
        ...(p.authors || []),
        ...(p.codes_or_devices || []),
      ]
        .join(' ')
        .toLowerCase()
      return haystack.includes(q)
    })
  }, [papers, query, selectedCategory, selectedJournal])

  const toggleExpand = (id) => {
    setExpandedIds((prev) => {
      const next = new Set(prev)
      if (next.has(id)) next.delete(id)
      else next.add(id)
      return next
    })
  }

  return (
    <section className="mt-10">
      <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="font-mono text-xs font-semibold uppercase tracking-widest text-slate-400">
            Section 2 — Field Scan
          </h2>
          <p className="mt-0.5 text-sm text-slate-400">
            Remaining triaged papers ({filtered.length} of {papers.length})
          </p>
        </div>

        {/* Search Input */}
        <div className="relative w-full sm:w-72">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search title, author, code, device..."
            className="h-9 w-full rounded-lg border border-slate-800 bg-obsidian-900 pl-9 pr-3 text-xs text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
          />
        </div>
      </div>

      {/* Category Filter Chips */}
      <div className="mb-3 flex flex-wrap items-center gap-1.5">
        <button
          type="button"
          onClick={() => setSelectedCategory('ALL')}
          className={`rounded-full border px-2.5 py-1 text-xs font-medium transition ${
            selectedCategory === 'ALL'
              ? 'border-sky-500/60 bg-sky-500/20 text-sky-200'
              : 'border-slate-800 bg-obsidian-900 text-slate-400 hover:text-slate-200'
          }`}
        >
          All Categories
        </button>
        {ALL_CATEGORIES.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() =>
              setSelectedCategory((prev) => (prev === cat ? 'ALL' : cat))
            }
            className={`rounded-full border px-2.5 py-1 text-xs font-medium transition ${
              selectedCategory === cat
                ? 'border-sky-500/60 bg-sky-500/20 text-sky-200'
                : 'border-slate-800 bg-obsidian-900 text-slate-400 hover:text-slate-200'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Journal Filter Pills */}
      {journals.length > 1 && (
        <div className="mb-4 flex flex-wrap items-center gap-1.5">
          <span className="mr-1 font-mono text-[10px] uppercase tracking-wider text-slate-500">
            Journal:
          </span>
          <button
            type="button"
            onClick={() => setSelectedJournal('ALL')}
            className={`rounded-md px-2 py-0.5 text-[11px] font-medium transition ${
              selectedJournal === 'ALL'
                ? 'bg-slate-700 text-slate-100'
                : 'bg-obsidian-900 text-slate-400 hover:text-slate-200'
            }`}
          >
            All
          </button>
          {journals.map((j) => (
            <button
              key={j}
              type="button"
              onClick={() =>
                setSelectedJournal((prev) => (prev === j ? 'ALL' : j))
              }
              className={`rounded-md px-2 py-0.5 text-[11px] font-medium transition ${
                selectedJournal === j
                  ? 'bg-slate-700 text-slate-100'
                  : 'bg-obsidian-900 text-slate-400 hover:text-slate-200'
              }`}
            >
              {j}
            </button>
          ))}
        </div>
      )}

      {/* Compact List */}
      {filtered.length === 0 ? (
        <div className="rounded-xl border border-slate-800/80 bg-obsidian-900/50 p-8 text-center text-xs text-slate-500">
          No field scan papers match the current filters.
        </div>
      ) : (
        <div className="divide-y divide-slate-800/80 overflow-hidden rounded-xl border border-slate-800/90 bg-obsidian-900/70">
          {filtered.map((paper) => {
            const isOpen = expandedIds.has(paper.id)
            return (
              <div key={paper.id} className="p-4 transition hover:bg-obsidian-850/60">
                <div className="flex items-start gap-3">
                  <button
                    type="button"
                    onClick={() => toggleExpand(paper.id)}
                    className="mt-1 shrink-0 text-slate-500 hover:text-slate-200"
                    aria-label="Toggle paper details"
                  >
                    {isOpen ? (
                      <ChevronDown className="h-4 w-4" />
                    ) : (
                      <ChevronRight className="h-4 w-4" />
                    )}
                  </button>

                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <ScoreBadge score={paper.significance_score} />
                      <span className="text-xs font-medium text-slate-400">
                        {paper.source_journal}
                      </span>
                      {(paper.categories || []).map((cat) => (
                        <CategoryBadge key={cat} category={cat} size="xs" />
                      ))}
                      {(paper.codes_or_devices || []).map((code) => (
                        <span
                          key={code}
                          className="rounded border border-slate-800 bg-obsidian-950 px-1.5 py-0.5 font-mono text-[10px] text-cyan-300"
                        >
                          {code}
                        </span>
                      ))}
                    </div>

                    <button
                      type="button"
                      onClick={() => toggleExpand(paper.id)}
                      className="mt-1.5 block text-left font-serif text-base font-semibold leading-snug text-slate-100 hover:text-sky-300"
                    >
                      {paper.title}
                    </button>

                    <p className="mt-1 text-xs text-slate-400">
                      {paper.headline}
                    </p>
                    {paper.executive_summary && !isOpen && (
                      <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-slate-300">
                        <span className="font-mono text-[10px] uppercase tracking-wider text-amber-300/90">
                          Executive Brief:{' '}
                        </span>
                        {paper.executive_summary}
                      </p>
                    )}
                  </div>

                  <div className="flex shrink-0 items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => onToggleStar(paper)}
                      className={`rounded-lg border p-1.5 transition ${
                        paper.is_starred
                          ? 'border-amber-400/50 bg-amber-500/15 text-amber-300'
                          : 'border-slate-800 text-slate-500 hover:border-slate-700 hover:text-slate-200'
                      }`}
                      title={paper.is_starred ? 'Unstar' : 'Star paper'}
                    >
                      <Star
                        className={`h-3.5 w-3.5 ${paper.is_starred ? 'fill-amber-400' : ''}`}
                      />
                    </button>
                    <a
                      href={paper.url}
                      target="_blank"
                      rel="noreferrer"
                      className="rounded-lg border border-slate-800 p-1.5 text-slate-400 transition hover:border-sky-500/50 hover:text-sky-300"
                      title="Open paper"
                    >
                      <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  </div>
                </div>

                {isOpen && (
                  <div className="mt-3 ml-7 space-y-3 border-t border-slate-800/80 pt-3 text-xs">
                    <p className="text-slate-400">
                      <span className="font-semibold text-slate-300">Authors:</span>{' '}
                      {(paper.authors || []).join(', ')}
                    </p>
                    {paper.executive_summary && (
                      <div className="rounded-lg border border-amber-500/20 bg-amber-500/[0.05] p-3">
                        <span className="font-mono text-[10px] font-semibold uppercase tracking-wider text-amber-300">
                          Executive Overview · DOE Office of Science Briefing
                        </span>
                        <p className="mt-1 leading-relaxed text-slate-100">
                          {paper.executive_summary}
                        </p>
                      </div>
                    )}
                    <div>
                      <span className="font-mono text-[10px] uppercase tracking-wider text-sky-400">
                        Why It Matters
                      </span>
                      <p className="mt-1 leading-relaxed text-slate-200">
                        {paper.why_it_matters}
                      </p>
                    </div>
                    <div>
                      <span className="font-mono text-[10px] uppercase tracking-wider text-slate-400">
                        Technical Summary
                      </span>
                      <p className="mt-1 leading-relaxed text-slate-300">
                        {paper.technical_summary}
                      </p>
                    </div>
                    <div>
                      <span className="font-mono text-[10px] uppercase tracking-wider text-slate-500">
                        Abstract
                      </span>
                      <p className="mt-1 leading-relaxed text-slate-400">
                        {paper.abstract}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}
