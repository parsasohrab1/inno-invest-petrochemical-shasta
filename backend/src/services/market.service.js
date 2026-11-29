/**
 * Market context service — deterministic monthly price series (FR-MKT-01/02).
 * The series is a lab-safe stand-in for live feeds (deferred to TRL 7).
 * Determinism guarantees BR-07 reproducibility for a given (product, months, seed).
 */

export const PRODUCTS = [
  { code: 'methanol', name: 'Methanol', unit: 'USD/t', basePriceUsdT: 330 },
  { code: 'ethylene', name: 'Ethylene', unit: 'USD/t', basePriceUsdT: 950 },
  { code: 'pet', name: 'PET (bottle grade)', unit: 'USD/t', basePriceUsdT: 1050 },
  { code: 'urea', name: 'Urea (prilled)', unit: 'USD/t', basePriceUsdT: 420 },
  { code: 'polymer-compound', name: 'Polymer compound', unit: 'USD/t', basePriceUsdT: 1800 },
  { code: 'mtbe', name: 'MTBE', unit: 'USD/t', basePriceUsdT: 780 },
  { code: 'btx', name: 'BTX (aromatics basket)', unit: 'USD/t', basePriceUsdT: 890 },
  { code: 'green-methanol', name: 'Green methanol (e-)', unit: 'USD/t', basePriceUsdT: 650 }
]

/** Mulberry32 — tiny deterministic PRNG. */
export function mulberry32(seed) {
  let a = seed >>> 0
  return function () {
    a |= 0
    a = (a + 0x6d2b79f5) | 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

const round1 = (v) => Math.round(v * 10) / 10

export function priceSeries(productCode, { months = 24, seed = 42 } = {}) {
  const product = PRODUCTS.find((p) => p.code === productCode)
  if (!product) return null

  const m = Math.min(Math.max(Number(months) || 24, 6), 60) // clamp 6..60 (FR-MKT-02 AC2)
  const rnd = mulberry32((Number(seed) || 42) + product.code.length * 7919)

  const now = new Date()
  const endMonthIndex = now.getUTCFullYear() * 12 + now.getUTCMonth() // 0-based month index
  const series = []
  for (let i = 0; i < m; i++) {
    const idx = endMonthIndex - m + 1 + i
    const year = Math.floor(idx / 12)
    const month = (idx % 12) + 1
    const trend = 1 + 0.004 * i
    const seasonal = 1 + 0.05 * Math.sin((2 * Math.PI * i) / 12)
    const noise = 1 + (rnd() - 0.5) * 0.08
    series.push({
      month: `${year}-${String(month).padStart(2, '0')}`,
      priceUsdT: round1(product.basePriceUsdT * trend * seasonal * noise)
    })
  }
  return { product, meta: { months: m, seed: Number(seed) || 42, deterministic: true }, series }
}
