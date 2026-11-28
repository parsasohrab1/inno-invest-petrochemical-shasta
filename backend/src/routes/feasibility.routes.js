import { Router } from 'express'
import { loadDb } from '../db.js'
import { requireAuth } from '../middleware/auth.js'
import { runFeasibility } from '../services/feasibility.service.js'

const router = Router()
router.use(requireAuth)

const BOUNDS = {
  discountRatePct: { min: 1, max: 60 },
  priceUsdT: { min: 0, exclusive: true },
  utilizationPct: { min: 30, max: 100 }
}

// FR-FEA-01..03 Compute with validated bounds and defaults
router.post('/', (req, res) => {
  const { projectId, assumptions = {} } = req.body || {}
  const db = loadDb()
  const project = db.projects.find((p) => p.id === projectId)
  if (!project) {
    return res.status(404).json({
      error: { code: 'PROJECT_NOT_FOUND', message: `No project with id ${projectId}` }
    })
  }
  if (typeof assumptions !== 'object' || assumptions == null || Array.isArray(assumptions)) {
    return res.status(400).json({
      error: { code: 'INVALID_ASSUMPTIONS', message: 'assumptions must be an object' }
    })
  }

  const details = []
  const { discountRatePct, priceUsdT, utilizationPct } = assumptions
  if (discountRatePct != null) {
    if (typeof discountRatePct !== 'number' || discountRatePct < BOUNDS.discountRatePct.min || discountRatePct > BOUNDS.discountRatePct.max) {
      details.push(`discountRatePct must be a number in [1, 60]`)
    }
  }
  if (priceUsdT != null) {
    if (typeof priceUsdT !== 'number' || priceUsdT <= 0) {
      details.push('priceUsdT must be a number > 0')
    }
  }
  if (utilizationPct != null) {
    if (typeof utilizationPct !== 'number' || utilizationPct < BOUNDS.utilizationPct.min || utilizationPct > BOUNDS.utilizationPct.max) {
      details.push('utilizationPct must be a number in [30, 100]')
    }
  }
  if (details.length > 0) {
    return res.status(400).json({
      error: { code: 'INVALID_ASSUMPTIONS', message: 'Assumptions out of validated bounds', details }
    })
  }

  res.json(runFeasibility(project, assumptions))
})

export default router
