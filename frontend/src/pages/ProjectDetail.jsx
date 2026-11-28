import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { navigate } from '../hooks.js'
import TrlBadge from '../components/TrlBadge.jsx'
import FeasibilityPanel from '../components/FeasibilityPanel.jsx'

export default function ProjectDetail({ projectId }) {
  const [project, setProject] = useState(null)
  const [error, setError] = useState('')
  const [inWatchlist, setInWatchlist] = useState(false)
  const [wlBusy, setWlBusy] = useState(false)

  useEffect(() => {
    api(`/projects/${projectId}`)
      .then((d) => setProject(d.project))
      .catch((e) => setError(e.message))
    api('/watchlist')
      .then((d) => setInWatchlist(d.projectIds.includes(projectId)))
      .catch(() => {})
  }, [projectId])

  async function toggleWatchlist() {
    setWlBusy(true)
    try {
      if (inWatchlist) {
        await api(`/watchlist/${projectId}`, { method: 'DELETE' })
        setInWatchlist(false)
      } else {
        await api('/watchlist', { method: 'POST', body: { projectId } })
        setInWatchlist(true)
      }
    } catch (e) {
      setError(e.message)
    } finally {
      setWlBusy(false)
    }
  }

  if (error) {
    return (
      <>
        <div className="empty-state">{error}</div>
        <div style={{ textAlign: 'center' }}>
          <a href="#/">← Back to dashboard</a>
        </div>
      </>
    )
  }
  if (!project) return <div className="loading">Loading project…</div>

  return (
    <>
      <div className="row" style={{ marginBottom: 8 }}>
        <a href="#/">← Dashboard</a>
      </div>
      <div className="row">
        <h1 className="page-title" style={{ margin: 0 }}>{project.name}</h1>
        <TrlBadge trl={project.trl} />
        <span className="chip status-chip">{project.status}</span>
      </div>
      <p className="page-sub">
        {project.code} · {project.region} · <button className="btn btn-ghost" style={{ padding: '4px 12px', fontSize: 13 }} onClick={toggleWatchlist} disabled={wlBusy}>
          {inWatchlist ? '★ In watchlist — remove' : '☆ Add to watchlist'}
        </button>
      </p>

      <div className="card">
        <h3>Opportunity sheet</h3>
        <table className="table">
          <tbody>
            <tr><td className="muted">Product chain</td><td>{project.product}</td></tr>
            <tr><td className="muted">Feedstock</td><td>{project.feedstock}</td></tr>
            <tr><td className="muted">Capacity</td><td>{project.capacityKtpa.toLocaleString()} ktpa</td></tr>
            <tr><td className="muted">CAPEX</td><td>${project.capexMusd}M</td></tr>
            <tr><td className="muted">OPEX (share of revenue)</td><td>{project.opexPctRevenue}%</td></tr>
            <tr><td className="muted">Base product price</td><td>${project.basePriceUsdT}/t</td></tr>
            <tr><td className="muted">Evaluation horizon</td><td>{project.lifetimeYears} years</td></tr>
            <tr><td className="muted">Emissions intensity</td><td>{project.emissionsKgCo2PerTon} kg CO2 / t product</td></tr>
            <tr><td className="muted">Technology readiness</td><td><TrlBadge trl={project.trl} /></td></tr>
            <tr><td className="muted">Ramp-up schedule</td><td>year 1: {Math.round((project.rampup?.[1] ?? 0.6) * 100)}% · year 2: {Math.round((project.rampup?.[2] ?? 0.85) * 100)}% · steady: {Math.round((project.rampup?.steady ?? 0.95) * 100)}%</td></tr>
            <tr><td className="muted">Notes</td><td>{project.description}</td></tr>
          </tbody>
        </table>
      </div>

      <div style={{ height: 16 }} />
      <FeasibilityPanel project={project} />

      <div style={{ height: 16 }} />
      <div className="row">
        <button className="btn btn-ghost" onClick={() => navigate('#/watchlist')}>Go to watchlist →</button>
      </div>
    </>
  )
}
