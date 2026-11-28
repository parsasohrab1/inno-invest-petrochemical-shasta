import { test } from 'node:test'
import assert from 'node:assert/strict'
import { hashPassword, verifyPassword } from '../src/password.js'
import { signToken, verifyToken } from '../src/jwt.js'

// NFR-2 / FR-AUTH-04 AC2 — scrypt password primitives
test('password hash round-trips and rejects wrong password', () => {
  const stored = hashPassword('Demo1234!')
  assert.match(stored, /^[0-9a-f]{32}:[0-9a-f]{128}$/)
  assert.equal(verifyPassword('Demo1234!', stored), true)
  assert.equal(verifyPassword('WrongPass1!', stored), false)
  assert.equal(verifyPassword('', stored), false)
  assert.equal(verifyPassword('Demo1234!', 'garbage'), false)
})

test('identical passwords produce different stored hashes (random salt)', () => {
  const a = hashPassword('SamePassword1!')
  const b = hashPassword('SamePassword1!')
  assert.notEqual(a, b)
})

// NFR-2 — HS256 JWT primitives
test('token round-trips with subject preserved', () => {
  const token = signToken({ sub: 'usr-x', email: 'x@shasta.ir', role: 'investor' })
  assert.equal(token.split('.').length, 3)
  const payload = verifyToken(token)
  assert.equal(payload.sub, 'usr-x')
  assert.equal(payload.role, 'investor')
  assert.ok(payload.exp > payload.iat)
})

test('tampered payload is rejected', () => {
  const token = signToken({ sub: 'usr-x', role: 'investor' })
  const [h, p, sig] = token.split('.')
  const forgedPayload = Buffer.from(
    JSON.stringify({ sub: 'usr-admin', role: 'admin', exp: Math.floor(Date.now() / 1000) + 9999 })
  ).toString('base64url')
  assert.equal(verifyToken(`${h}.${forgedPayload}.${sig}`), null)
})

test('signature from a different secret is rejected', () => {
  const token = signToken({ sub: 'usr-x' })
  const [h, p] = token.split('.')
  const badSig = 'AAAA'.repeat(8) // wrong length is caught; make same length below
  const sameLengthSig = 'A'.repeat(token.split('.')[2].length)
  assert.equal(verifyToken(`${h}.${p}.${badSig}`), null)
  assert.equal(verifyToken(`${h}.${p}.${sameLengthSig}`), null)
})

test('expired token is rejected', () => {
  const token = signToken({ sub: 'usr-x' }, -10)
  assert.equal(verifyToken(token), null)
})

test('malformed tokens are rejected', () => {
  assert.equal(verifyToken('not-a-token'), null)
  assert.equal(verifyToken('a.b'), null)
  assert.equal(verifyToken(''), null)
  assert.equal(verifyToken(null), null)
  assert.equal(verifyToken(undefined), null)
  assert.equal(verifyToken(123), null)
})
