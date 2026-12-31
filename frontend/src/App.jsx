import React, { useCallback, useEffect, useRef, useState } from 'react'
import { FlaskConical, Play, Sparkles } from 'lucide-react'
import { api } from './api'
import { Header } from './components/Header'
import { RunStatusBanner } from './components/RunStatusBanner'
import { HeroCard } from './components/HeroCard'
import { FieldScanList } from './components/FieldScanList'
import { SavedArchive } from './components/SavedArchive'

export default function App() {
  const [activeTab, setActiveTab] = useState('briefing')
  const [health, setHealth] = useState(null)
  const [briefing, setBriefing] = useState(null)
  const [savedPapers, setSavedPapers] = useState([])
  const [activeRun, setActiveRun] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const pollTimerRef = useRef(null)

  const stopPolling = useCallback(() => {
    if (pollTimerRef.current) {
      clearInterval(pollTimerRef.current)
      pollTimerRef.current = null
    }
  }, [])

  const loadBriefing = useCallback(async (date = null) => {
    const data = date
      ? await api.getBriefingByDate(date)
      : await api.getLatestBriefing()
    setBriefing(data)
    return data
  }, [])

  const loadSaved = useCallback(async () => {
    const items = await api.getSavedPapers()
    setSavedPapers(items)
  }, [])

  const loadAll = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      const [healthData, briefingData, savedData] = await Promise.all([
        api.getHealth(),
        api.getLatestBriefing(),
        api.getSavedPapers(),
      ])
      setHealth(healthData)
      setBriefing(briefingData)
      setSavedPapers(savedData)
    } catch (err) {
      setError(err.message || 'Failed to connect to Fusion Pulse API')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadAll()
    return () => stopPolling()
  }, [loadAll, stopPolling])

  const handleDateChange = async (newDate) => {
    try {
      await loadBriefing(newDate)
    } catch (err) {
      setError(err.message)
    }
  }

  const handleRunIngest = async (mode = 'live') => {
    setError(null)
    stopPolling()
    try {
      const run = await api.triggerIngest(mode)
      setActiveRun(run)

      pollTimerRef.current = setInterval(async () => {
        try {
          const updated = await api.getIngestStatus(run.id)
          setActiveRun(updated)
          if (updated.status !== 'running') {
            stopPolling()
            await Promise.all([loadBriefing(updated.briefing_date), loadSaved()])
          }
        } catch (pollErr) {
          stopPolling()
          setError(pollErr.message)
        }
      }, 1000)
    } catch (err) {
      setError(err.message || 'Failed to trigger briefing run')
    }
  }

  const handleToggleStar = async (paper) => {
    const nextStar = !paper.is_starred
    try {
      const updated = await api.updatePaper(paper.id, { is_starred: nextStar })
      setBriefing((prev) => {
        if (!prev) return prev
        const patch = (list) =>
          list.map((p) => (p.id === updated.id ? updated : p))
        return {
          ...prev,
          highlights: patch(prev.highlights),
          field_scan: patch(prev.field_scan),
        }
      })
      await loadSaved()
    } catch (err) {
      setError(err.message)
    }
  }

  const handleSaveNotes = async (paperId, notes) => {
    const updated = await api.updatePaper(paperId, { notes })
    setSavedPapers((prev) =>
      prev.map((p) => (p.id === updated.id ? updated : p))
    )
    setBriefing((prev) => {
      if (!prev) return prev
      const patch = (list) =>
        list.map((p) => (p.id === updated.id ? updated : p))
      return {
        ...prev,
        highlights: patch(prev.highlights),
        field_scan: patch(prev.field_scan),
      }
    })
  }

  const isRunning = activeRun?.status === 'running'

  return (
    <div className="min-h-screen bg-obsidian-950 text-slate-100">
      <Header
        activeTab={activeTab}
        onTabChange={setActiveTab}
        briefingDate={briefing?.briefing_date || ''}
        availableDates={briefing?.available_dates || []}
        onDateChange={handleDateChange}
        onRunIngest={handleRunIngest}
        isRunning={isRunning}
        savedCount={savedPapers.length}
        totalPapers={briefing?.total_count || 0}
        geminiConfigured={Boolean(health?.gemini_configured)}
      />

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <RunStatusBanner
          run={activeRun}
          onDismiss={() => setActiveRun(null)}
        />

        {error && (
          <div className="mb-6 rounded-xl border border-rose-500/40 bg-rose-950/30 px-4 py-3 text-xs text-rose-200">
            {error}
          </div>
        )}

        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((n) => (
              <div
                key={n}
                className="h-44 animate-pulse rounded-2xl border border-slate-800/80 bg-obsidian-900/60"
              />
            ))}
          </div>
        ) : activeTab === 'saved' ? (
          <SavedArchive
            papers={savedPapers}
            onToggleStar={handleToggleStar}
            onSaveNotes={handleSaveNotes}
          />
        ) : !briefing || briefing.total_count === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-800 bg-obsidian-900/50 px-6 py-16 text-center">
            <Sparkles className="mx-auto h-9 w-9 text-sky-400" />
            <h2 className="mt-4 font-serif text-2xl font-semibold text-slate-100">
              No Morning Briefing Yet for {briefing?.briefing_date || 'Today'}
            </h2>
            <p className="mx-auto mt-2 max-w-lg text-sm text-slate-400">
              Trigger a live ingestion run from arXiv (<code className="font-mono text-sky-300">physics.plasm-ph</code>)
              and fusion journals, or load a curated demo briefing to test the full pipeline end-to-end right away.
            </p>
            <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
              <button
                type="button"
                disabled={isRunning}
                onClick={() => handleRunIngest('live')}
                className="inline-flex items-center gap-2 rounded-lg bg-sky-500 px-4 py-2 text-xs font-semibold text-slate-950 transition hover:bg-sky-400 disabled:opacity-50"
              >
                <Play className="h-3.5 w-3.5 fill-current" />
                Run Live Briefing Now
              </button>
              <button
                type="button"
                disabled={isRunning}
                onClick={() => handleRunIngest('mock')}
                className="inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-obsidian-900 px-4 py-2 text-xs font-semibold text-slate-200 transition hover:border-amber-400/50 hover:text-amber-300 disabled:opacity-50"
              >
                <FlaskConical className="h-3.5 w-3.5 text-amber-400" />
                Seed Demo Briefing
              </button>
            </div>
          </div>
        ) : (
          <>
            {/* Section 1 — Significant Advancements (Hero Cards) */}
            <section>
              <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
                <div>
                  <h2 className="font-mono text-xs font-semibold uppercase tracking-widest text-sky-400">
                    Section 1 — Significant Advancements
                  </h2>
                  <p className="mt-0.5 text-sm text-slate-400">
                    {briefing.highlights_fallback_used
                      ? 'Top-ranked papers for this date (no papers scored ≥ 8).'
                      : `${briefing.highlights.length} high-significance breakthroughs (score ≥ 8) for ${briefing.briefing_date}.`}
                  </p>
                </div>
                {health?.next_scheduled_run && (
                  <span className="font-mono text-[11px] text-slate-500">
                    Next daily cron: {new Date(health.next_scheduled_run).toLocaleString()}
                  </span>
                )}
              </div>

              <div className="space-y-5">
                {briefing.highlights.map((paper) => (
                  <HeroCard
                    key={paper.id}
                    paper={paper}
                    onToggleStar={handleToggleStar}
                  />
                ))}
              </div>
            </section>

            {/* Section 2 — Field Scan */}
            <FieldScanList
              papers={briefing.field_scan}
              onToggleStar={handleToggleStar}
            />
          </>
        )}
      </main>
    </div>
  )
}
