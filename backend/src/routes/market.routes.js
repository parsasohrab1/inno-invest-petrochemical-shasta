import { Router } from 'express'
import { requireAuth } from '../middleware/auth.js'
import { PRODUCTS, priceSeries } from '../services/market.service.js'

const router = Router()
router.use(requireAuth)

// FR-MKT-01 Product metadata
router.get('/products', (_req, res) => {
  res.json({ count: PRODUCTS.length, products: PRODUCTS })
})

// FR-MKT-02 Deterministic price series
router.get('/prices', (req, res) => {
  const { product, months, seed } = req.query
  const result = priceSeries(String(product || ''), {
    months: months != null ? Number(months) : 24,
    seed: seed != null ? Number(seed) : 42
  })
  if (!result) {
    return res.status(404).json({
      error: { code: 'PRODUCT_NOT_FOUND', message: `Unknown product code: ${product}` }
    })
  }
  res.json(result)
})

export default router
