import { Router } from 'express'
import { loadDb } from '../db.js'
import { requireAuth } from '../middleware/auth.js'

const router = Router()
router.use(requireAuth) // BR-02: catalog is confidential

// FR-PROJ-01 List with filters
router.get('/', (req, res) => {
  const db = loadDb()
  const { q, region, product, minTrl } = req.query

  let projects = [...db.projects]
  if (region) projects = projects.filter((p) => p.region === region)
  if (product) projects = projects.filter((p) => p.product === product)
  if (minTrl != null && minTrl !== '') {
    const min = Number(minTrl)
    if (!Number.isInteger(min) || min < 1 || min > 9) {
      return res.status(400).json({
        error: { code: 'VALIDATION_ERROR', message: 'minTrl must be an integer in [1, 9]' }
      })
    }
    projects = projects.filter((p) => p.trl >= min)
  }
  if (q) {
    const needle = String(q).toLowerCase()
    projects = projects.filter(
      (p) =>
        p.name.toLowerCase().includes(needle) ||
        p.description.toLowerCase().includes(needle) ||
        p.code.toLowerCase().includes(needle)
    )
  }
  res.json({ count: projects.length, projects })
})

// FR-PROJ-02 Detail
router.get('/:id', (req, res) => {
  const db = loadDb()
  const project = db.projects.find((p) => p.id === req.params.id)
  if (!project) {
    return res.status(404).json({
      error: { code: 'PROJECT_NOT_FOUND', message: `No project with id ${req.params.id}` }
    })
  }
  res.json({ project })
})

export default router
