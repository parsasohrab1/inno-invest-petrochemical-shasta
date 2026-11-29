import express from 'express'
import { config } from './config.js'
import { loadDb } from './db.js'
import authRoutes from './routes/auth.routes.js'
import projectRoutes from './routes/projects.routes.js'
import feasibilityRoutes from './routes/feasibility.routes.js'
import marketRoutes from './routes/market.routes.js'
import watchlistRoutes from './routes/watchlist.routes.js'

export const SERVICE_NAME = 'iips-backend'
export const SERVICE_VERSION = '0.4.0'

export function createApp() {
  const app = express()

  app.use(express.json({ limit: '256kb' }))

  // Minimal CORS (PoC scope)
  app.use((req, res, next) => {
    res.setHeader('Access-Control-Allow-Origin', config.corsOrigin)
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization')
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
    if (req.method === 'OPTIONS') return res.sendStatus(204)
    next()
  })

  // FR-SYS-01 Health (public)
  app.get('/api/v1/health', (_req, res) => {
    res.json({
      status: 'ok',
      service: SERVICE_NAME,
      version: SERVICE_VERSION,
      uptimeSec: Math.round(process.uptime()),
      projects: loadDb().projects.length
    })
  })

  app.use('/api/v1/auth', authRoutes)
  app.use('/api/v1/projects', projectRoutes)
  app.use('/api/v1/feasibility', feasibilityRoutes)
  app.use('/api/v1/market', marketRoutes)
  app.use('/api/v1/watchlist', watchlistRoutes)

  // 404
  app.use((req, res) => {
    res.status(404).json({
      error: { code: 'NOT_FOUND', message: `No route for ${req.method} ${req.path}` }
    })
  })

  // Error handler
  // eslint-disable-next-line no-unused-vars
  app.use((err, req, res, next) => {
    if (err && err.type === 'entity.parse.failed') {
      return res.status(400).json({
        error: { code: 'BAD_JSON', message: 'Request body is not valid JSON' }
      })
    }
    console.error(err)
    res.status(500).json({
      error: { code: 'INTERNAL', message: 'Unexpected server error' }
    })
  })

  return app
}
