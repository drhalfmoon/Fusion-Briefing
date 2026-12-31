import React from 'react'
import { AlertCircle, CheckCircle2, Loader2, X } from 'lucide-react'

export function RunStatusBanner({ run, onDismiss }) {
  if (!run) return null

  const isRunning = run.status === 'running'
  const isFailed = run.status === 'failed'

  const style = isFailed
    ? 'border-rose-500/40 bg-rose-950/30 text-rose-200'
    : isRunning
      ? 'border-sky-500/40 bg-sky-950/30 text-sky-100'
      : 'border-emerald-500/40 bg-emerald-950/25 text-emerald-100'

  return (
    <div className={`no-print mb-6 rounded-xl border px-4 py-3 text-xs ${style}`}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-2.5">
          {isRunning ? (
            <Loader2 className="mt-0.5 h-4 w-4 shrink-0 animate-spin text-sky-400" />
          ) : isFailed ? (
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose-400" />
          ) : (
            <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
          )}
          <div>
            <p className="font-medium leading-relaxed">{run.current_step}</p>
            <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 font-mono text-[11px] opacity-80">
              <span>Mode: {run.mode}</span>
              <span>Fetched: {run.fetched_count}</span>
              <span>New: {run.new_count}</span>
              <span>Triaged: {run.triaged_count}</span>
              <span>Highlights: {run.highlights_count}</span>
            </div>
            {run.error_message && (
              <p className="mt-1 font-mono text-[11px] text-rose-300">
                Error: {run.error_message}
              </p>
            )}
          </div>
        </div>
        {!isRunning && onDismiss && (
          <button
            type="button"
            onClick={onDismiss}
            className="rounded p-1 opacity-70 transition hover:bg-white/10 hover:opacity-100"
            aria-label="Dismiss status banner"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>
    </div>
  )
}
