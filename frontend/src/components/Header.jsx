import React from 'react'
import {
  Atom,
  Bookmark,
  Calendar,
  Download,
  FlaskConical,
  Newspaper,
  Play,
  RefreshCw,
} from 'lucide-react'
import { api } from '../api'

export function Header({
  activeTab,
  onTabChange,
  briefingDate,
  availableDates,
  onDateChange,
  onRunIngest,
  isRunning,
  savedCount,
  totalPapers,
  geminiConfigured,
}) {
  const dateOptions = availableDates.includes(briefingDate)
    ? availableDates
    : [briefingDate, ...availableDates].filter(Boolean)

  return (
    <header className="no-print sticky top-0 z-30 border-b border-slate-800/90 bg-obsidian-950/90 backdrop-blur-md">
      <div className="mx-auto max-w-6xl px-4 py-4 sm:px-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          {/* Brand */}
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-sky-500/30 bg-sky-500/10 text-sky-400">
              <Atom className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2.5">
                <h1 className="font-serif text-xl font-bold tracking-tight text-slate-50">
                  Fusion Pulse
                </h1>
                <span
                  className={`rounded-full border px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider ${
                    geminiConfigured
                      ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                      : 'border-amber-500/30 bg-amber-500/10 text-amber-300'
                  }`}
                >
                  {geminiConfigured ? 'Gemini Live' : 'Local / Demo Mode'}
                </span>
              </div>
              <p className="text-xs text-slate-400">
                Daily Nuclear Fusion Theory &amp; Plasma Physics Morning Briefing
              </p>
            </div>
          </div>

          {/* Controls */}
          <div className="flex flex-wrap items-center gap-2.5">
            {/* Date Selector */}
            <div className="relative flex items-center">
              <Calendar className="pointer-events-none absolute left-2.5 h-3.5 w-3.5 text-slate-400" />
              <select
                aria-label="Select briefing date"
                value={briefingDate || ''}
                onChange={(e) => onDateChange(e.target.value)}
                className="h-9 rounded-lg border border-slate-700/80 bg-obsidian-900 pl-8 pr-7 font-mono text-xs text-slate-100 focus:border-sky-500 focus:outline-none focus:ring-1 focus:ring-sky-500"
              >
                {dateOptions.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
            </div>

            {/* Run Live Briefing */}
            <button
              type="button"
              disabled={isRunning}
              onClick={() => onRunIngest('live')}
              className="inline-flex h-9 items-center gap-1.5 rounded-lg bg-sky-500 px-3.5 text-xs font-semibold text-slate-950 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {isRunning ? (
                <RefreshCw className="h-3.5 w-3.5 animate-spin" />
              ) : (
                <Play className="h-3.5 w-3.5 fill-current" />
              )}
              {isRunning ? 'Running...' : 'Run Briefing Now'}
            </button>

            {/* Seed Demo Briefing */}
            <button
              type="button"
              disabled={isRunning}
              onClick={() => onRunIngest('mock')}
              title="Populate a realistic demo briefing immediately without external network or API key"
              className="inline-flex h-9 items-center gap-1.5 rounded-lg border border-slate-700/80 bg-obsidian-900 px-3 text-xs font-medium text-slate-200 transition hover:border-slate-600 hover:bg-obsidian-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <FlaskConical className="h-3.5 w-3.5 text-amber-400" />
              Seed Demo
            </button>

            {/* Export PDF */}
            <a
              href={briefingDate && totalPapers > 0 ? api.getPdfUrl(briefingDate) : undefined}
              onClick={(e) => {
                if (!briefingDate || totalPapers === 0) e.preventDefault()
              }}
              className={`inline-flex h-9 items-center gap-1.5 rounded-lg border px-3 text-xs font-medium transition ${
                briefingDate && totalPapers > 0
                  ? 'border-slate-700/80 bg-obsidian-900 text-slate-200 hover:border-sky-500/50 hover:text-sky-300'
                  : 'cursor-not-allowed border-slate-800 bg-obsidian-900/50 text-slate-500'
              }`}
            >
              <Download className="h-3.5 w-3.5" />
              Export PDF
            </a>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="mt-4 flex items-center gap-2 border-t border-slate-800/70 pt-3">
          <button
            type="button"
            onClick={() => onTabChange('briefing')}
            className={`inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === 'briefing'
                ? 'bg-slate-800 text-slate-50'
                : 'text-slate-400 hover:bg-slate-900 hover:text-slate-200'
            }`}
          >
            <Newspaper className="h-3.5 w-3.5" />
            Morning Briefing
            <span className="rounded-full bg-slate-900 px-1.5 py-0.5 font-mono text-[10px] text-slate-300">
              {totalPapers}
            </span>
          </button>

          <button
            type="button"
            onClick={() => onTabChange('saved')}
            className={`inline-flex items-center gap-2 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
              activeTab === 'saved'
                ? 'bg-slate-800 text-slate-50'
                : 'text-slate-400 hover:bg-slate-900 hover:text-slate-200'
            }`}
          >
            <Bookmark className="h-3.5 w-3.5" />
            Saved Archive
            <span className="rounded-full bg-slate-900 px-1.5 py-0.5 font-mono text-[10px] text-amber-300">
              {savedCount}
            </span>
          </button>
        </div>
      </div>
    </header>
  )
}
