import { test } from 'node:test'
import assert from 'node:assert/strict'
import {
  buildCashFlows,
  npv,
  irr,
  discountedPaybackYears,
  runFeasibility
} from '../src/services/feasibility.service.js'

const tolerance = (value, expected, eps) =>
  assert.ok(Math.abs(value - expected) <= eps, `expected ${value} ~= ${expected} (±${eps})`)

// FR-FEA-04 AC1 — NPV known value
test('NPV of [-1000,300,400,500,600] at 10% equals 388.7713', () => {
  const flows = [-1000, 300, 400, 500, 600]
  tolerance(npv(0.1, flows), 388.77126, 1e-3)
})

test('NPV at rate 0 is the undiscounted sum', () => {
  tolerance(npv(0, [-100, 50, 60]), 10, 1e-9)
})

// FR-FEA-04 AC2 — IRR known value + NPV(IRR) consistency
test('IRR of [-100,110] is 10%', () => {
  const r = irr([-100, 110])
  assert.ok(r != null)
  tolerance(r, 0.1, 1e-6)
})

test('NPV(IRR(flows), flows) is approximately zero (property test)', () => {
  const flows = [-1000, 300, 400, 500, 600]
  const r = irr(flows)
  assert.ok(r != null, 'IRR should exist for this vector')
  tolerance(npv(r, flows), 0, 1e-4)
})

// FR-FEA-04 AC3 — no sign change -> null
test('IRR returns null for all-positive and all-negative vectors', () => {
  assert.equal(irr([100, 110, 120]), null)
  assert.equal(irr([-100, -110, -120]), null)
})

// FR-FEA-04 AC4 — discounted payback
test('payback of [-1000, 250 x5] at 0% is exactly 4.0 years', () => {
  const flows = [-1000, 250, 250, 250, 250, 250]
  tolerance(discountedPaybackYears(0, flows), 4.0, 1e-9)
})

test('payback returns null when flows never recover CAPEX (10% case)', () => {
  const flows = [-1000, 250, 250, 250, 250, 250]
  assert.equal(discountedPaybackYears(0.1, flows), null)
})

// FR-FEA-01/03 — engine behaviour on a realistic project fixture
const project = {
  id: 'prj-fix-01',
  capacityKtpa: 1650,
  capexMusd: 850,
  opexPctRevenue: 52,
  basePriceUsdT: 330,
  lifetimeYears: 20,
  rampup: { 1: 0.6, 2: 0.85, steady: 0.95 }
}

test('cash flows follow ramp-up schedule (60%, 85%, 95%)', () => {
  const { flows } = buildCashFlows(project, {})
  assert.equal(flows.length, 21)
  assert.equal(flows[0], -850)
  // year 1: 1,650,000 t * 0.60 * 330 USD/t = 326.7 MUSD revenue; EBITDA = *0.48
  tolerance(flows[1], 156.816, 1e-6)
  // year 3 steady: revenue 517.275, EBITDA 248.292
  tolerance(flows[3], 248.292, 1e-6)
})

test('default run uses 18% hurdle and base price; steady-state math exact', () => {
  const result = runFeasibility(project, {})
  assert.equal(result.assumptions.discountRatePct, 18)
  assert.equal(result.assumptions.priceUsdT, 330)
  assert.equal(result.assumptions.utilizationPct, null)
  tolerance(result.annualRevenueMusd, 517.275, 1e-6)
  tolerance(result.annualEbitdaMusd, 248.292, 1e-6)
  assert.equal(result.cashFlows.length, 21)
  assert.ok(Number.isFinite(result.npvMusd))
  assert.ok(result.irrPct > 0 && result.irrPct < 100)
  assert.ok(result.discountedPaybackYears > 0 && result.discountedPaybackYears < 20)
})

test('utilization override scales revenue and EBITDA', () => {
  const result = runFeasibility(project, { utilizationPct: 80 })
  // 1,650,000 * 0.80 * 330 / 1e6 = 435.6
  tolerance(result.annualRevenueMusd, 435.6, 1e-6)
  tolerance(result.annualEbitdaMusd, 209.088, 1e-6)
})

test('engine is deterministic (FR-FEA-01 AC1 / BR-07)', () => {
  const a = JSON.stringify(runFeasibility(project, { discountRatePct: 15 }))
  const b = JSON.stringify(runFeasibility(project, { discountRatePct: 15 }))
  assert.equal(a, b)
})

test('higher discount rate lowers NPV (monotonicity)', () => {
  const npvLow = runFeasibility(project, { discountRatePct: 10 }).npvMusd
  const npvHigh = runFeasibility(project, { discountRatePct: 30 }).npvMusd
  assert.ok(npvLow > npvHigh, `NPV@10% (${npvLow}) should exceed NPV@30% (${npvHigh})`)
})
