import React, { useState } from 'react'
import { Bookmark, Check, ExternalLink, Save, Star } from 'lucide-react'
import { CategoryBadge, ScoreBadge } from './CategoryBadge'

function SavedPaperCard({ paper, onToggleStar, onSaveNotes }) {
  const [notes, setNotes] = useState(paper.notes || '')
  const [saving, setSaving] = useState(false)
  const [savedFlag, setSavedFlag] = useState(false)

  const handleSave = async () => {
    setSaving(true)
    try {
      await onSaveNotes(paper.id, notes)
      setSavedFlag(true)
      setTimeout(() => setSavedFlag(false), 1800)
    } finally {
      setSaving(false)
    }
  }

  return (
    <article className="rounded-2xl border border-slate-800/90 bg-obsidian-900/80 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <ScoreBadge score={paper.significance_score} />
          <span className="rounded-md bg-slate-800/80 px-2 py-0.5 text-xs font-medium text-slate-300">
            {paper.source_journal}
          </span>
          <span className="font-mono text-[11px] text-slate-500">
            Briefing {paper.briefing_date}
          </span>
          {(paper.categories || []).map((cat) => (
            <CategoryBadge key={cat} category={cat} size="xs" />
          ))}
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => onToggleStar(paper)}
            className="inline-flex items-center gap-1 rounded-lg border border-amber-400/50 bg-amber-500/15 px-2.5 py-1 text-xs font-medium text-amber-300 transition hover:bg-amber-500/25"
          >
            <Star className="h-3.5 w-3.5 fill-amber-400" />
            Saved
          </button>
          <a
            href={paper.url}
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-700/80 bg-obsidian-950/60 px-2.5 py-1 text-xs font-medium text-slate-300 hover:border-sky-500/50 hover:text-sky-300"
          >
            Paper
            <ExternalLink className="h-3 w-3" />
          </a>
        </div>
      </div>

      <h3 className="mt-3 font-serif text-lg font-semibold text-slate-50">
        {paper.title}
      </h3>
      <p className="mt-1 text-xs text-slate-400">{paper.headline}</p>

      {paper.executive_summary && (
        <div className="mt-3 rounded-xl border border-amber-500/20 bg-amber-500/[0.05] p-3.5">
          <div className="mb-1 font-mono text-[10px] font-semibold uppercase tracking-widest text-amber-300">
            Executive Overview · DOE Office of Science Briefing
          </div>
          <p className="text-xs leading-relaxed text-slate-200">
            {paper.executive_summary}
          </p>
        </div>
      )}

      {/* Personal Notes Editor */}
      <div className="mt-4">
        <label
          htmlFor={`notes-${paper.id}`}
          className="mb-1.5 block font-mono text-[10px] font-semibold uppercase tracking-widest text-slate-400"
        >
          Personal Research Notes
        </label>
        <textarea
          id={`notes-${paper.id}`}
          rows={3}
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Add personal notes, follow-up equations, or code benchmark ideas..."
          className="w-full rounded-xl border border-slate-800 bg-obsidian-950/80 p-3 text-xs leading-relaxed text-slate-100 placeholder-slate-500 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
        />
        <div className="mt-2 flex items-center justify-end gap-2">
          {savedFlag && (
            <span className="inline-flex items-center gap-1 text-xs text-emerald-400">
              <Check className="h-3.5 w-3.5" />
              Notes saved
            </span>
          )}
          <button
            type="button"
            disabled={saving}
            onClick={handleSave}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs font-medium text-slate-100 transition hover:bg-slate-700 disabled:opacity-50"
          >
            <Save className="h-3.5 w-3.5" />
            {saving ? 'Saving...' : 'Save Notes'}
          </button>
        </div>
      </div>
    </article>
  )
}

export function SavedArchive({ papers, onToggleStar, onSaveNotes }) {
  if (!papers || papers.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-800 bg-obsidian-900/40 p-12 text-center">
        <Bookmark className="mx-auto h-8 w-8 text-slate-600" />
        <h3 className="mt-3 font-serif text-lg font-semibold text-slate-200">
          Your Saved Archive is Empty
        </h3>
        <p className="mt-1 text-xs text-slate-400">
          Star any paper from the Morning Briefing or Field Scan to bookmark it
          here with your personal research notes.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="mb-2">
        <h2 className="font-mono text-xs font-semibold uppercase tracking-widest text-amber-400">
          Section 3 — Saved / Starred Archive
        </h2>
        <p className="mt-0.5 text-sm text-slate-400">
          {papers.length} bookmarked {papers.length === 1 ? 'paper' : 'papers'} with persistent local notes.
        </p>
      </div>
      {papers.map((paper) => (
        <SavedPaperCard
          key={paper.id}
          paper={paper}
          onToggleStar={onToggleStar}
          onSaveNotes={onSaveNotes}
        />
      ))}
    </div>
  )
}
