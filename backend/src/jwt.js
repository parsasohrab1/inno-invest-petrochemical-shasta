import crypto from 'node:crypto'
import { config } from './config.js'

const b64url = (input) => Buffer.from(input).toString('base64url')

/**
 * Minimal HS256 JWT implementation (RFC 7519) on Node crypto.
 * Avoids external dependencies while remaining spec-compliant.
 */
export function signToken(payload, ttlSeconds = config.jwtTtlSeconds) {
  const now = Math.floor(Date.now() / 1000)
  const header = { alg: 'HS256', typ: 'JWT' }
  const body = { ...payload, iat: now, exp: now + ttlSeconds }
  const h = b64url(JSON.stringify(header))
  const p = b64url(JSON.stringify(body))
  const signature = crypto
    .createHmac('sha256', config.jwtSecret)
    .update(`${h}.${p}`)
    .digest('base64url')
  return `${h}.${p}.${signature}`
}

export function verifyToken(token) {
  if (typeof token !== 'string') return null
  const parts = token.split('.')
  if (parts.length !== 3) return null
  const [h, p, sig] = parts
  const expected = crypto.createHmac('sha256', config.jwtSecret).update(`${h}.${p}`).digest()
  let given
  try {
    given = Buffer.from(sig, 'base64url')
  } catch {
    return null
  }
  if (given.length !== expected.length || !crypto.timingSafeEqual(given, expected)) return null
  let payload
  try {
    payload = JSON.parse(Buffer.from(p, 'base64url').toString('utf8'))
  } catch {
    return null
  }
  if (typeof payload.exp !== 'number' || payload.exp * 1000 < Date.now()) return null
  return payload
}
