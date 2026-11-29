export default function PriceChart({ values, labels, height = 180, color = '#2dd4bf', formatValue }) {
  if (!values || values.length < 2) return <div className="loading">Not enough data</div>
  const width = 760
  const pad = { top: 14, right: 14, bottom: 26, left: 56 }
  const innerW = width - pad.left - pad.right
  const innerH = height - pad.top - pad.bottom
  const min = Math.min(...values)
  const max = Math.max(...values)
  const span = max - min || 1
  const x = (i) => pad.left + (i * innerW) / (values.length - 1)
  const y = (v) => pad.top + innerH - ((v - min) / span) * innerH

  const linePoints = values.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ')
  const areaPoints = `${pad.left},${pad.top + innerH} ${linePoints} ${x(values.length - 1).toFixed(1)},${pad.top + innerH}`

  const gridLines = [0, 0.25, 0.5, 0.75, 1]
  const fmt = formatValue || ((v) => v.toFixed(0))
  const labelEvery = Math.max(1, Math.ceil(values.length / 8))

  return (
    <svg viewBox={`0 0 ${width} ${height}`} style={{ width: '100%', height: 'auto' }} role="img">
      <defs>
        <linearGradient id="areaFill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={color} stopOpacity="0.35" />
          <stop offset="100%" stopColor={color} stopOpacity="0.02" />
        </linearGradient>
      </defs>
      {gridLines.map((g) => {
        const gy = pad.top + innerH - g * innerH
        const gv = min + g * span
        return (
          <g key={g}>
            <line x1={pad.left} y1={gy} x2={width - pad.right} y2={gy} stroke="#22314f" strokeWidth="1" />
            <text x={pad.left - 8} y={gy + 4} textAnchor="end" fontSize="11" fill="#8fa3c8">
              {fmt(gv)}
            </text>
          </g>
        )
      })}
      <polygon points={areaPoints} fill="url(#areaFill)" />
      <polyline points={linePoints} fill="none" stroke={color} strokeWidth="2" strokeLinejoin="round" />
      {labels &&
        labels.map((l, i) =>
          i % labelEvery === 0 ? (
            <text key={i} x={x(i)} y={height - 8} textAnchor="middle" fontSize="11" fill="#8fa3c8">
              {l}
            </text>
          ) : null
        )}
    </svg>
  )
}
