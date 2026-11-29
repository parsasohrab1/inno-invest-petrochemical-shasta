import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { after, test } from 'node:test'
import assert from 'node:assert/strict'

// Hermetic store: point the PoC JSON store at a temp dir BEFORE importing db.js.
process.env.IIPS_DATA_DIR = fs.mkdtempSync(path.join(os.tmpdir(), 'iips-itest-'))

const { createApp } = await import('../src/app.js')

const app = createApp()
const server = app.listen(0)
const port = server.address().port
const base = `http://127.0.0.1:${port}/api/v1`

async function call(method, url, { token, body } = {}) {
  const res = await fetch(`${base}${url}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    body: body === undefined ? undefined : JSON.stringify(body)
  })
  const text = await res.text()
  const json = text ? JSON.parse(text) : null
  return { status: res.status, body: json }
}

after(() => {
  server.close()
})

// ---------- FR-SYS-01 ----------
test('health is public and reports seeded project count', async () => {
  const r = await call('GET', '/health')
  assert.equal(r.status, 200)
  assert.equal(r.body.status, 'ok')
  assert.equal(r.body.projects, 8)
})

// ---------- FR-AUTH-04 guard ----------
test('projects without token -> 401 NO_TOKEN', async () => {
  const r = await call('GET', '/projects')
  assert.equal(r.status, 401)
  assert.equal(r.body.error.code, 'NO_TOKEN')
})

test('tampered token -> 401 INVALID_TOKEN', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const parts = login.body.token.split('.')
  const forged = `${parts[0]}.${Buffer.from(JSON.stringify({ sub: 'usr-admin01', role: 'admin', exp: 9999999999 })).toString('base64url')}.${parts[2]}`
  const r = await call('GET', '/projects', { token: forged })
  assert.equal(r.status, 401)
  assert.equal(r.body.error.code, 'INVALID_TOKEN')
})

// ---------- FR-AUTH-02 login ----------
test('seeded demo user logs in with investor role', async () => {
  const r = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  assert.equal(r.status, 200)
  assert.ok(r.body.token.split('.').length === 3)
  assert.equal(r.body.user.role, 'investor')
  assert.equal(r.body.user.passwordHash, undefined)
})

test('wrong password -> 401 INVALID_CREDENTIALS (no enumeration)', async () => {
  const r1 = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Nope1234!' }
  })
  const r2 = await call('POST', '/auth/login', {
    body: { email: 'ghost@shasta.ir', password: 'Nope1234!' }
  })
  assert.equal(r1.status, 401)
  assert.equal(r2.status, 401)
  assert.equal(r1.body.error.code, 'INVALID_CREDENTIALS')
  assert.equal(r2.body.error.code, 'INVALID_CREDENTIALS')
})

// ---------- FR-AUTH-01 register ----------
test('register creates investor; duplicates and bad input rejected', async () => {
  const ok = await call('POST', '/auth/register', {
    body: { email: 'NewInvestor@Shasta.ir', password: 'GoodPass123', displayName: 'New One' }
  })
  assert.equal(ok.status, 201)
  assert.equal(ok.body.user.role, 'investor')
  assert.equal(ok.body.user.email, 'newinvestor@shasta.ir')

  const dup = await call('POST', '/auth/register', {
    body: { email: 'newinvestor@shasta.ir', password: 'GoodPass123' }
  })
  assert.equal(dup.status, 409)
  assert.equal(dup.body.error.code, 'EMAIL_TAKEN')

  const weak = await call('POST', '/auth/register', {
    body: { email: 'other@shasta.ir', password: 'short' }
  })
  assert.equal(weak.status, 400)
  assert.equal(weak.body.error.code, 'WEAK_PASSWORD')

  const badEmail = await call('POST', '/auth/register', {
    body: { email: 'not-an-email', password: 'GoodPass123' }
  })
  assert.equal(badEmail.status, 400)
  assert.equal(badEmail.body.error.code, 'INVALID_EMAIL')
})

// ---------- FR-AUTH-03 me ----------
test('auth/me echoes the token subject', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const r = await call('GET', '/auth/me', { token: login.body.token })
  assert.equal(r.status, 200)
  assert.equal(r.body.user.email, 'demo@shasta.ir')
})

// ---------- FR-PROJ-01/02/03 ----------
test('catalog list, filters and detail behave per spec', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const token = login.body.token

  const all = await call('GET', '/projects', { token })
  assert.equal(all.status, 200)
  assert.equal(all.body.count, 8)
  assert.ok(all.body.projects.every((p) => Number.isInteger(p.trl) && p.trl >= 1 && p.trl <= 9))

  const byRegion = await call('GET', '/projects?region=Assaluyeh', { token })
  assert.equal(byRegion.body.count, 2)

  const byProduct = await call('GET', '/projects?product=methanol', { token })
  assert.equal(byProduct.body.count, 1)
  assert.equal(byProduct.body.projects[0].id, 'prj-meh-01')

  const byTrl = await call('GET', '/projects?minTrl=9', { token })
  assert.equal(byTrl.body.count, 5)

  const byQ = await call('GET', '/projects?q=methanol', { token })
  assert.equal(byQ.body.count, 2)

  const badTrl = await call('GET', '/projects?minTrl=abc', { token })
  assert.equal(badTrl.status, 400)
  assert.equal(badTrl.body.error.code, 'VALIDATION_ERROR')

  const detail = await call('GET', '/projects/prj-meh-01', { token })
  assert.equal(detail.status, 200)
  assert.equal(detail.body.project.code, 'MEH-1650-ASL')
  assert.equal(detail.body.project.feedstock, 'Natural gas (South Pars)')

  const missing = await call('GET', '/projects/prj-none', { token })
  assert.equal(missing.status, 404)
  assert.equal(missing.body.error.code, 'PROJECT_NOT_FOUND')
})

// ---------- FR-FEA-01/02/03 ----------
test('feasibility default run, determinism, bounds and errors', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const token = login.body.token

  const r1 = await call('POST', '/feasibility', { token, body: { projectId: 'prj-meh-01' } })
  assert.equal(r1.status, 200)
  assert.equal(r1.body.assumptions.discountRatePct, 18)
  assert.equal(r1.body.assumptions.priceUsdT, 330)
  assert.equal(r1.body.assumptions.utilizationPct, null)
  assert.ok(Math.abs(r1.body.annualRevenueMusd - 517.275) < 1e-6)
  assert.ok(Math.abs(r1.body.annualEbitdaMusd - 248.292) < 1e-6)
  assert.equal(r1.body.cashFlows.length, 21)
  assert.ok(r1.body.irrPct > 0 && r1.body.irrPct < 100)

  const r2 = await call('POST', '/feasibility', { token, body: { projectId: 'prj-meh-01' } })
  assert.equal(JSON.stringify(r1.body), JSON.stringify(r2.body), 'deterministic result')

  const override = await call('POST', '/feasibility', {
    token,
    body: { projectId: 'prj-meh-01', assumptions: { discountRatePct: 25, priceUsdT: 300 } }
  })
  assert.equal(override.status, 200)
  assert.equal(override.body.assumptions.discountRatePct, 25)
  assert.ok(override.body.npvMusd < r1.body.npvMusd, 'higher hurdle lowers NPV')

  const bad = await call('POST', '/feasibility', {
    token,
    body: { projectId: 'prj-meh-01', assumptions: { discountRatePct: 99 } }
  })
  assert.equal(bad.status, 400)
  assert.equal(bad.body.error.code, 'INVALID_ASSUMPTIONS')
  assert.ok(Array.isArray(bad.body.error.details) && bad.body.error.details.length === 1)

  const missing = await call('POST', '/feasibility', {
    token,
    body: { projectId: 'prj-none' }
  })
  assert.equal(missing.status, 404)
})

// ---------- FR-MKT-01/02 ----------
test('market products list and deterministic price series', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const token = login.body.token

  const products = await call('GET', '/market/products', { token })
  assert.equal(products.status, 200)
  assert.equal(products.body.count, 8)
  assert.ok(products.body.products.every((p) => p.unit === 'USD/t' && p.basePriceUsdT > 0))

  const s1 = await call('GET', '/market/prices?product=methanol&months=24&seed=42', { token })
  const s2 = await call('GET', '/market/prices?product=methanol&months=24&seed=42', { token })
  assert.equal(s1.status, 200)
  assert.equal(JSON.stringify(s1.body), JSON.stringify(s2.body), 'deterministic series')
  assert.equal(s1.body.series.length, 24)
  assert.ok(s1.body.series.every((pt) => /^\d{4}-\d{2}$/.test(pt.month) && pt.priceUsdT > 0))

  const clamped = await call('GET', '/market/prices?product=urea&months=100', { token })
  assert.equal(clamped.body.meta.months, 60)

  const unknown = await call('GET', '/market/prices?product=nope', { token })
  assert.equal(unknown.status, 404)
  assert.equal(unknown.body.error.code, 'PRODUCT_NOT_FOUND')
})

// ---------- FR-WATCH-01/02/03 ----------
test('watchlist add/list/remove with per-user scope and conflicts', async () => {
  const a = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const b = await call('POST', '/auth/register', {
    body: { email: 'wl-user@shasta.ir', password: 'Watchlist1' }
  })
  const ta = a.body.token
  const tb = b.body.token

  const empty = await call('GET', '/watchlist', { token: ta })
  assert.equal(empty.status, 200)
  assert.equal(empty.body.count, 0)

  const add = await call('POST', '/watchlist', { token: ta, body: { projectId: 'prj-eth-01' } })
  assert.equal(add.status, 201)
  assert.deepEqual(add.body.projectIds, ['prj-eth-01'])

  const dup = await call('POST', '/watchlist', { token: ta, body: { projectId: 'prj-eth-01' } })
  assert.equal(dup.status, 409)
  assert.equal(dup.body.error.code, 'WATCHLIST_ITEM_EXISTS')

  const listed = await call('GET', '/watchlist', { token: ta })
  assert.equal(listed.body.count, 1)
  assert.equal(listed.body.projects[0].name, 'Mahshahr Ethylene Cracker')

  // user B has an isolated, empty watchlist (FR-WATCH-02 AC1)
  const otherUser = await call('GET', '/watchlist', { token: tb })
  assert.equal(otherUser.body.count, 0)

  const unknown = await call('POST', '/watchlist', { token: ta, body: { projectId: 'prj-none' } })
  assert.equal(unknown.status, 404)

  const removed = await call('DELETE', '/watchlist/prj-eth-01', { token: ta })
  assert.equal(removed.status, 204)

  const again = await call('DELETE', '/watchlist/prj-eth-01', { token: ta })
  assert.equal(again.status, 404)
  assert.equal(again.body.error.code, 'WATCHLIST_ITEM_NOT_FOUND')
})

// ---------- FR-SYS 404 envelope ----------
test('unknown route returns the standard error envelope', async () => {
  const login = await call('POST', '/auth/login', {
    body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
  })
  const r = await call('GET', '/definitely-not-a-route', { token: login.body.token })
  assert.equal(r.status, 404)
  assert.equal(r.body.error.code, 'NOT_FOUND')
})
