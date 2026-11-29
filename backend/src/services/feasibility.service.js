/**
 * Feasibility engine — pure, deterministic functions (FR-FEA-01..04, NFR-4/5).
 * Monetary units: MUSD. Cash-flow convention: CF[0] = -CAPEX at t=0,
 * CF[t] = EBITDA proxy at end of year t (tax/financing excluded at TRL 4).
 */

const round = (value, digits) => Number(value.toFixed(digits))

export function buildCashFlows(project, assumptions) {
  const price = assumptions.priceUsdT ?? project.basePriceUsdT
  const ramp = project.rampup || {}
  const steady = ramp.steady ?? 0.95
  const utilOverride =
    assumptions.utilizationPct != null ? assumptions.utilizationPct / 100 : null

  const flows = [-project.capexMusd]
  for (let t = 1; t <= project.lifetimeYears; t++) {
    const utilization = utilOverride ?? ramp[t] ?? steady
    const revenueMusd = (project.capacityKtpa * 1000 * utilization * price) / 1e6
    const ebitdaMusd = revenueMusd * (1 - project.opexPctRevenue / 100)
    flows.push(round(ebitdaMusd, 3))
  }
  return { flows, price }
}

export function npv(rate, flows) {
  return flows.reduce((acc, cf, t) => acc + cf / Math.pow(1 + rate, t), 0)
}

export function irr(flows, lo = -0.9, hi = 3.0, iterations = 80) {
  let fLo = npv(lo, flows)
  let fHi = npv(hi, flows)
  if (!Number.isFinite(fLo) || !Number.isFinite(fHi)) return null
  if (fLo === 0) return lo
  if (fHi === 0) return hi
  if (fLo * fHi > 0) return null // no sign change in bracket -> no IRR (FR-FEA-04 AC3)
  let mid = lo
  for (let i = 0; i < iterations; i++) {
    mid = (lo + hi) / 2
    const fMid = npv(mid, flows)
    if (fMid === 0) break
    if (fLo * fMid < 0) {
      hi = mid
      fHi = fMid
    } else {
      lo = mid
      fLo = fMid
    }
  }
  return mid
}

/**
 * Discounted payback in fractional years, or null when never recovered (FR-FEA-04 AC4).
 */
export function discountedPaybackYears(rate, flows) {
  let cum = 0
  for (let t = 0; t < flows.length; t++) {
    const discounted = flows[t] / Math.pow(1 + rate, t)
    const prev = cum
    cum += discounted
    if (t > 0 && prev < 0 && cum >= 0) {
      return (t - 1) + -prev / (cum - prev)
    }
  }
  return cum >= 0 ? 0 : null
}

export function runFeasibility(project, assumptions = {}) {
  const normalized = {
    discountRatePct: assumptions.discountRatePct ?? 18, // RULE-1 default hurdle
    priceUsdT: assumptions.priceUsdT ?? project.basePriceUsdT,
    utilizationPct: assumptions.utilizationPct ?? null
  }

  const { flows } = buildCashFlows(project, normalized)
  const rate = normalized.discountRatePct / 100

  const resultNpv = npv(rate, flows)
  const resultIrr = irr(flows)
  const payback = discountedPaybackYears(rate, flows)
  const positiveSum = flows.slice(1).reduce((a, b) => a + b, 0)
  const roiPct = ((positiveSum - project.capexMusd) / project.capexMusd) * 100

  // Steady-state reference values (year >= 3)
  const steadyFlows = buildCashFlows(project, {
    priceUsdT: normalized.priceUsdT,
    utilizationPct: normalized.utilizationPct
  })
  const annualRevenueMusd = round(
    (project.capacityKtpa * 1000 * (normalized.utilizationPct != null ? normalized.utilizationPct / 100 : project.rampup?.steady ?? 0.95) * steadyFlows.price) / 1e6,
    3
  )
  const annualEbitdaMusd = round(
    annualRevenueMusd * (1 - project.opexPctRevenue / 100),
    3
  )

  return {
    projectId: project.id,
    engineVersion: '1.0.0',
    assumptions: {
      discountRatePct: normalized.discountRatePct,
      priceUsdT: normalized.priceUsdT,
      utilizationPct: normalized.utilizationPct
    },
    annualRevenueMusd,
    annualEbitdaMusd,
    cashFlows: flows,
    npvMusd: round(resultNpv, 3),
    irrPct: resultIrr == null ? null : round(resultIrr * 100, 4),
    discountedPaybackYears: payback == null ? null : round(payback, 3),
    roiPct: round(roiPct, 2)
  }
}
