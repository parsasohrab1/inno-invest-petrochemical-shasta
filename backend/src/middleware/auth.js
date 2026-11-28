import { verifyToken } from '../jwt.js'
import { loadDb } from '../db.js'

/** Bearer-token guard (FR-AUTH-04). */
export function requireAuth(req, res, next) {
  const header = req.headers.authorization || ''
  const match = header.match(/^Bearer (.+)$/)
  if (!match) {
    return res.status(401).json({
      error: { code: 'NO_TOKEN', message: 'Authorization header with Bearer token is required' }
    })
  }
  const payload = verifyToken(match[1])
  if (!payload || !payload.sub) {
    return res.status(401).json({
      error: { code: 'INVALID_TOKEN', message: 'Token is invalid or expired' }
    })
  }
  const user = loadDb().users.find((u) => u.id === payload.sub)
  if (!user) {
    return res.status(401).json({
      error: { code: 'USER_NOT_FOUND', message: 'Token subject no longer exists' }
    })
  }
  req.user = { id: user.id, email: user.email, displayName: user.displayName, role: user.role }
  next()
}

export function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.role)) {
      return res.status(403).json({
        error: { code: 'FORBIDDEN', message: `Requires role: ${roles.join(' or ')}` }
      })
    }
    next()
  }
}
