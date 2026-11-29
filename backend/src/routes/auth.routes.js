import crypto from 'node:crypto'
import { Router } from 'express'
import { loadDb, persist } from '../db.js'
import { hashPassword, verifyPassword } from '../password.js'
import { signToken } from '../jwt.js'
import { requireAuth } from '../middleware/auth.js'

const router = Router()
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

const publicUser = (u) => ({
  id: u.id,
  email: u.email,
  displayName: u.displayName,
  role: u.role,
  createdAt: u.createdAt
})

// FR-AUTH-01 Register
router.post('/register', (req, res) => {
  const { email, password, displayName } = req.body || {}
  if (!email || typeof email !== 'string' || !EMAIL_RE.test(email)) {
    return res.status(400).json({
      error: { code: 'INVALID_EMAIL', message: 'A valid email address is required' }
    })
  }
  if (!password || typeof password !== 'string' || password.length < 8) {
    return res.status(400).json({
      error: { code: 'WEAK_PASSWORD', message: 'Password must be at least 8 characters' }
    })
  }
  const db = loadDb()
  const normalizedEmail = email.toLowerCase()
  if (db.users.some((u) => u.email.toLowerCase() === normalizedEmail)) {
    return res.status(409).json({
      error: { code: 'EMAIL_TAKEN', message: 'An account with this email already exists' }
    })
  }
  const user = {
    id: `usr-${crypto.randomUUID().slice(0, 8)}`,
    email: normalizedEmail,
    displayName: (displayName && String(displayName).slice(0, 80)) || email.split('@')[0],
    role: 'investor',
    passwordHash: hashPassword(password),
    createdAt: new Date().toISOString()
  }
  db.users.push(user)
  persist()
  res.status(201).json({
    token: signToken({ sub: user.id, email: user.email, role: user.role }),
    user: publicUser(user)
  })
})

// FR-AUTH-02 Login (identical 401 for unknown email and wrong password — no enumeration)
router.post('/login', (req, res) => {
  const { email, password } = req.body || {}
  const db = loadDb()
  const user =
    email && typeof email === 'string'
      ? db.users.find((u) => u.email.toLowerCase() === email.toLowerCase())
      : null
  if (!user || !verifyPassword(password, user.passwordHash)) {
    return res.status(401).json({
      error: { code: 'INVALID_CREDENTIALS', message: 'Email or password is incorrect' }
    })
  }
  res.json({
    token: signToken({ sub: user.id, email: user.email, role: user.role }),
    user: publicUser(user)
  })
})

// FR-AUTH-03 Current user
router.get('/me', requireAuth, (req, res) => {
  res.json({ user: req.user })
})

export default router
