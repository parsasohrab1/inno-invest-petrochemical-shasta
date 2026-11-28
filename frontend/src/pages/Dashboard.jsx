import { useEffect, useMemo, useState } from 'react'
import { api } from '../api.js'
import { fmtMusd } from '../hooks.js'
import ProjectCard from '../components/ProjectCard.jsx'
import Sparkline from '../components/Sparkline.jsx'
import PriceChart from '../components/PriceChart.jsx'

const REGIONS = ['Assaluyeh', 'Mahshahr', 'Tabriz', 'Shiraz', 'Tehran', 'Bandar Imam']

export default function Dashboard() {
  const [products, setProducts] = useState([])
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [series, setSeries] = useState(null)
  const [projects, setProjects] = useState([])
  const [filters, setFilters] = useState({ q: '', region: '', product: '', minTrl: '' })
  const [error, setError] = useState('')

  useEffect(() => {
    api('/market/products')
      .then((d) => {
        setProducts(d.products)
        if (d.products.length > 0) setSelectedProduct((cur) => cur || d.products[0].code)
      })
      .catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    if (!selectedProduct) return
    api(`/market/prices?product=${encodeURIComponent(selectedProduct)}&months=24&seed=42`)
      .then(setSeries)
      .catch(() => setSeries(null))
  }, [selectedProduct])

  useEffect(() => {
    const params = new URLSearchParams()
    if (filters.q) params.set('q', filters.q)
    if (filters.region) params.set('region', filters.region)
    if (filters.product) params.set('product', filters.product)
    if (filters.minTrl) params.set('minTrl', filters.minTrl)
    api(`/projects?${params.toString()}`)
      .then((d) => setProjects(d.projects))
      .catch((e) => setError(e.message))
  }, [filters])

  const kpis = useMemo(() => {
    const capex = projects.reduce((acc, p) => acc + p.capexMusd, 0)
    const avgTrl = projects.length ? projects.reduce((acc, p) => acc + p.trl, 0) / projects.length : 0
    const early = projects.filter((p) => p.trl < 7).length
    return { capex, avgTrl, early, count: projects.length }
  }, [projects])

  const lastPoint = series?.series?.at(-1)
  const firstPoint = series?.series?.[0]
  const deltaPct =
    firstPoint && lastPoint ? ((lastPoint.priceUsdT - firstPoint.priceUsdT) / firstPoint.priceUsdT) * 100 : null

  return (
    <>
      <h1 className="page-title">Investment dashboard</h1>
      <p className="page-sub">Petrochemical opportunity catalog with deterministic market context — lab environment (TRL 4)</p>

      {error && <div className="form-error">{error}</div>}

      <div className="market-strip">
        {products.map((p) => {
          const s = p.code === selectedProduct ? series : null
          const isSel = p.code === selectedProduct
          return (
            <div key={p.code} className={`market-chip ${isSel ? 'selected' : ''}`} onClick={() => setSelectedProduct(p.code)}>
              <div className="mc-name">{p.name}</div>
              <div className="mc-price">
                {s?.series?.at(-1) ? `$${s.series.at(-1).priceUsdT}` : `$${p.basePriceUsdT}`}
                <span className="muted small">/t</span>
              </div>
              {s && <Sparkline values={s.series.map((x) => x.priceUsdT)} />}
            </div>
          )
        })}
      </div>

      {series && (
        <div className="card" style={{ marginBottom: 16 }}>
          <div className="row" style={{ marginBottom: 8 }}>
            <h3 style={{ margin: 0 }}>{series.product.name} — 24-month reference series</h3>
            <div className="spacer" />
            {deltaPct != null && (
              <span className={`mc-delta ${deltaPct >= 0 ? 'up' : 'down'}`}>
                {deltaPct >= 0 ? '▲' : '▼'} {Math.abs(deltaPct).toFixed(1)}% / 24m · seed {series.meta.seed}
              </span>
            )}
          </div>
          <PriceChart
            values={series.series.map((x) => x.priceUsdT)}
            labels={series.series.map((x) => x.month)}
            formatValue={(v) => `$${v.toFixed(0)}`}
          />
          <div className="chart-note">Deterministic seeded generator (BR-07) — lab stand-in for live IME/MOSC feeds planned at TRL 7.</div>
        </div>
      )}

      <div className="kpi-row">
        <div className="kpi">
          <div className="kpi-label">Opportunities</div>
          <div className="kpi-value accent">{kpis.count}</div>
          <div className="kpi-hint">matching current filters</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Pipeline CAPEX</div>
          <div className="kpi-value gold">{fmtMusd(kpis.capex)}</div>
          <div className="kpi-hint">sum of visible projects</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Avg TRL</div>
          <div className="kpi-value">{kpis.avgTrl.toFixed(1)}</div>
          <div className="kpi-hint">technology readiness</div>
        </div>
        <div className="kpi">
          <div className="kpi-label">Early-stage routes</div>
          <div className="kpi-value">{kpis.early}</div>
          <div className="kpi-hint">TRL &lt; 7 — higher tech risk</div>
        </div>
      </div>

      <div className="card">
        <h3>Filters</h3>
        <div className="form-grid">
          <div className="field">
            <label>Search</label>
            <input className="input" placeholder="name / description / code" value={filters.q} onChange={(e) => setFilters((f) => ({ ...f, q: e.target.value }))} />
          </div>
          <div className="field">
            <label>Region</label>
            <select className="input" value={filters.region} onChange={(e) => setFilters((f) => ({ ...f, region: e.target.value }))}>
              <option value="">All regions</option>
              {REGIONS.map((r) => (
                <option key={r} value={r}>{r}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Product</label>
            <select className="input" value={filters.product} onChange={(e) => setFilters((f) => ({ ...f, product: e.target.value }))}>
              <option value="">All products</option>
              {products.map((p) => (
                <option key={p.code} value={p.code}>{p.name}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Min TRL</label>
            <select className="input" value={filters.minTrl} onChange={(e) => setFilters((f) => ({ ...f, minTrl: e.target.value }))}>
              <option value="">Any</option>
              {[9, 8, 7, 6, 5, 4].map((t) => (
                <option key={t} value={t}>{`TRL ≥ ${t}`}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      <div style={{ height: 16 }} />
      {projects.length === 0 ? (
        <div className="empty-state">No projects match the current filters.</div>
      ) : (
        <div className="grid">
          {projects.map((p) => (
            <ProjectCard key={p.id} project={p} />
          ))}
        </div>
      )}
    </>
  )
}
