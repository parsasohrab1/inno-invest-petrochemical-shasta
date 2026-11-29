export default function TrlBadge({ trl }) {
  if (trl == null) return null
  const cls = trl >= 7 ? 'trl-high' : trl >= 4 ? 'trl-mid' : 'trl-low'
  const meaning = trl >= 7 ? 'proven' : trl >= 4 ? 'validated' : 'research'
  return (
    <span className={`badge ${cls}`} title={`Technology Readiness Level ${trl} (${meaning})`}>
      TRL {trl}
    </span>
  )
}
