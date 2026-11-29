import { Router } from 'express'
import { loadDb, persist } from '../db.js'
import { requireAuth } from '../middleware/auth.js'

const router = Router()
router.use(requireAuth)

function getWatchlist(db, userId) {
  if (!db.watchlists[userId]) db.watchlists[userId] = []
  return db.watchlists[userId]
}

// FR-WATCH-02 List (per-user scope)
router.get('/', (req, res) => {
  const db = loadDb()
  const ids = getWatchlist(db, req.user.id)
  const projects = ids
    .map((id) => db.projects.find((p) => p.id === id))
    .filter(Boolean)
  res.json({ count: ids.length, projectIds: ids, projects })
})

// FR-WATCH-01 Add
router.post('/', (req, res) => {
  const { projectId } = req.body || {}
  const db = loadDb()
  const project = db.projects.find((p) => p.id === projectId)
  if (!project) {
    return res.status(404).json({
      error: { code: 'PROJECT_NOT_FOUND', message: `No project with id ${projectId}` }
    })
  }
  const list = getWatchlist(db, req.user.id)
  if (list.includes(projectId)) {
    return res.status(409).json({
      error: { code: 'WATCHLIST_ITEM_EXISTS', message: 'Project is already in the watchlist' }
    })
  }
  list.push(projectId)
  persist()
  res.status(201).json({ count: list.length, projectIds: list })
})

// FR-WATCH-03 Remove
router.delete('/:projectId', (req, res) => {
  const db = loadDb()
  const list = getWatchlist(db, req.user.id)
  const idx = list.indexOf(req.params.projectId)
  if (idx === -1) {
    return res.status(404).json({
      error: {
        code: 'WATCHLIST_ITEM_NOT_FOUND',
        message: `Project ${req.params.projectId} is not in the watchlist`
      }
    })
  }
  list.splice(idx, 1)
  persist()
  res.status(204).end()
})

export default router
