import { useEffect, useState } from 'react'

export function useHashRoute() {
  const [hash, setHash] = useState(() => window.location.hash || '#/')
  useEffect(() => {
    const onChange = () => setHash(window.location.hash || '#/')
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])
  return hash
}

export function navigate(to) {
  window.location.hash = to
}

/** Parse "#/project/prj-01" into ["project", "prj-01"]. */
export function parseHash(hash) {
  const clean = (hash || '#/').replace(/^#\/?/, '')
  return clean.split('/').filter(Boolean)
}

export const fmtMusd = (v) =>
  v == null ? '—' : `${v >= 1000 ? (v / 1000).toFixed(2) + ' B' : v.toFixed(1)} M$`

export const fmtPct = (v, digits = 1) => (v == null ? '—' : `${v.toFixed(digits)}%`)

export const fmtYears = (v) => (v == null ? '—' : `${v.toFixed(1)} y`)
