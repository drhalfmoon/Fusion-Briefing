import React from 'react'

const CATEGORY_STYLES = {
  'AI/ML & Surrogates': 'bg-violet-500/15 text-violet-300 border-violet-500/30',
  'MHD & Stability': 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  'Transport & Turbulence': 'bg-sky-500/15 text-sky-300 border-sky-500/30',
  'Stellarator Optimization': 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  'Disruptions & Runaway Electrons': 'bg-rose-500/15 text-rose-300 border-rose-500/30',
  'Exascale & Digital Twins': 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30',
  'Novel Theory & Methods': 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
}

export function CategoryBadge({ category, size = 'sm' }) {
  const style =
    CATEGORY_STYLES[category] ||
    'bg-slate-800 text-slate-300 border-slate-700'
  const sizeClass =
    size === 'xs' ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-0.5 text-xs'

  return (
    <span
      className={`inline-flex items-center rounded-full border font-medium tracking-tight ${style} ${sizeClass}`}
    >
      {category}
    </span>
  )
}

export function ScoreBadge({ score }) {
  let color = 'bg-slate-800 text-slate-300 border-slate-700'
  if (score >= 9) {
    color = 'bg-amber-500/20 text-amber-300 border-amber-400/50 shadow-sm shadow-amber-500/10'
  } else if (score >= 8) {
    color = 'bg-sky-500/20 text-sky-300 border-sky-400/50'
  } else if (score >= 6) {
    color = 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
  }

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 font-mono text-xs font-semibold ${color}`}
      title={`Significance Score: ${score} / 10`}
    >
      <span>{score}</span>
      <span className="text-[10px] opacity-60">/10</span>
    </span>
  )
}
