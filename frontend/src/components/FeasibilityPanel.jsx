import { useState } from 'react'
import { api } from '../api.js'
import { fmtMusd, fmtPct, fmtYears } from '../hooks.js'
import PriceChart from './PriceChart.jsx'

const DEFAULTS = { discountRatePct: 18, priceUsdT: '', utilizationPct: '' }

export default function FeasibilityPanel({ project }) {
  const [form, setForm] = useState({ ...DEFAULTS, priceUsdT: String(project.basePriceUsdT) })
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [running, setRunning] = useState(false)

  const set = (key) => (e) => setForm((f) => ({ ...f, [key]: e.target.value }))

  async function run(e) {
    e.preventDefault()
    setRunning(true)
    setError('')
    try {
      const assumptions = { discountRatePct: Number(form.discountRatePct) }
      if (form.priceUsdT !== '') assumptions.priceUsdT = Number(form.priceUsdT)
      if (form.utilizationPct !== '') assumptions.utilizationPct = Number(form.utilizationPct)
      const data = await api('/feasibility', {
        method: 'POST',
        body: { projectId: project.id, assumptions }
      })
      setResult(data)
    } catch (err) {
      setError(err.details?.length ? `${err.message}: ${err.details.join('; ')}` : err.message)
      setResult(null)
    } finally {
      setRunning(false)
    }
  }

  const verdict = result
    ? result.irrPct != null && result.irrPct > form.discountRatePct
      ? { cls: 'pass', tag: 'PASS', text: `IRR exceeds the ${form.discountRatePct}% hurdle rate — screening signal positive.` }
      : result.irrPct != null && result.irrPct > form.discountRatePct - 5
        ? { cls: 'warn', tag: 'BORDERLINE', text: 'IRR is close to the hurdle rate — sensitivity analysis recommended (TRL 6 feature).' }
        : { cls: 'fail', tag: 'HOLD', text: 'IRR does not clear the hurdle rate under current assumptions.' }
    : null

  return (
    <div className="card">
      <h3>Feasibility engine</h3>
      <form onSubmit={run} className="form-grid">
        <div className="field">
          <label>Discount rate % (default 18 = hurdle)</label>
          <input className="input" type="number" step="0.5" min="1" max="60" value={form.discountRatePct} onChange={set('discountRatePct')} required />
        </div>
        <div className="field">
          <label>Price USD/t (base {project.basePriceUsdT})</label>
          <input className="input" type="number" step="1" min="1" value={form.priceUsdT} onChange={set('priceUsdT')} />
        </div>
        <div className="field">
          <label>Utilization % (blank = ramp 60/85/95)</label>
          <input className="input" type="number" step="1" min="30" max="100" value={form.utilizationPct} onChange={set('utilizationPct')} />
        </div>
        <div className="field">
          <button className="btn" type="submit" disabled={running}>
            {running ? 'Running…' : 'Run feasibility'}
          </button>
        </div>
      </form>
      <div className="form-error">{error}</div>

      {result && (
        <>
          <div className="result-kpis" style={{ marginTop: 14 }}>
            <div className="kpi">
              <div className="kpi-label">NPV</div>
              <div className={`kpi-value ${result.npvMusd >= 0 ? 'accent' : ''}`} style={result.npvMusd < 0 ? { color: 'var(--danger)' } : undefined}>
                {fmtMusd(result.npvMusd)}
              </div>
              <div className="kpi-hint">at {result.assumptions.discountRatePct}%</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">IRR</div>
              <div className="kpi-value gold">{fmtPct(result.irrPct, 2)}</div>
              <div className="kpi-hint">{result.irrPct == null ? 'no sign change' : 'bisection, 80 iters'}</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Discounted payback</div>
              <div className="kpi-value">{fmtYears(result.discountedPaybackYears)}</div>
              <div className="kpi-hint">{result.discountedPaybackYears == null ? 'beyond horizon' : 'fractional years'}</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Lifetime ROI</div>
              <div className="kpi-value">{fmtPct(result.roiPct, 0)}</div>
              <div className="kpi-hint">ΣEBITDA / CAPEX</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Steady revenue</div>
              <div className="kpi-value">{fmtMusd(result.annualRevenueMusd)}</div>
              <div className="kpi-hint">per year ≥ y3</div>
            </div>
            <div className="kpi">
              <div className="kpi-label">Steady EBITDA</div>
              <div className="kpi-value">{fmtMusd(result.annualEbitdaMusd)}</div>
              <div className="kpi-hint">per year ≥ y3</div>
            </div>
          </div>

          <div style={{ marginTop: 16 }}>
            <PriceChart
              values={result.cashFlows}
              labels={result.cashFlows.map((_, i) => (i === 0 ? 't0' : `y${i}`))}
              height={170}
              formatValue={(v) => v.toFixed(0)}
            />
            <div className="chart-note">
              Cash-flow vector (MUSD): t0 = −CAPEX, y1..y{result.cashFlows.length - 1} = EBITDA proxy. Engine v{result.engineVersion} — deterministic, assumptions echoed for audit.
            </div>
          </div>

          {verdict && (
            <div className={`verdict ${verdict.cls}`}>
              <span className="verdict-tag">{verdict.tag}</span> — {verdict.text}
            </div>
          )}
        </>
      )}
    </div>
  )
}
