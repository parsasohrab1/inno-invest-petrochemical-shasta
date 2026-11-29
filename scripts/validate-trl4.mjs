#!/usr/bin/env node
/**
 * TRL 4 lab validation orchestrator for InnoInvest Petrochemical — Shasta.
 *
 * Executes the full TRL 4 exit pipeline (SRS section 8):
 *   1. Backend unit + integration suites (node:test, TAP)
 *   2. Frontend production build (vite)
 *   3. Live API smoke sequence against a booted server on an ephemeral port
 *   4. Generates docs/VALIDATION.md with pass/fail counts, latencies,
 *      requirement traceability matrix and the TRL 4 statement.
 *
 * Exit code 0 only if every gate is green.
 */

import { spawn, spawnSync } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const BACKEND = path.join(ROOT, 'backend')
const FRONTEND = path.join(ROOT, 'frontend')
const REPORT = path.join(ROOT, 'docs', 'VALIDATION.md')

const startedAt = new Date()
const t0 = Date.now()

const results = {
  tests: null,
  build: null,
  smoke: null
}

function banner(text) {
  console.log(`\n=== ${text} ===`)
}

/* ---------------- 1. Backend test suites ---------------- */
banner('1/4 Backend unit + integration suites')
const testRun = spawnSync(process.execPath, ['--test', '--test-reporter', 'tap'], {
  cwd: BACKEND,
  encoding: 'utf8',
  timeout: 120000
})
const testOutput = `${testRun.stdout || ''}${testRun.stderr || ''}`
const passMatch = testOutput.match(/^# pass (\d+)/m)
const failMatch = testOutput.match(/^# fail (\d+)/m)
const testsPassed = testRun.status === 0 && passMatch && (!failMatch || Number(failMatch[1]) === 0)
results.tests = {
  ok: testsPassed,
  pass: passMatch ? Number(passMatch[1]) : 0,
  fail: failMatch ? Number(failMatch[1]) : -1,
  durationMs: testRun.duration ?? null,
  exitCode: testRun.status
}
console.log(`backend suites: pass=${results.tests.pass} fail=${results.tests.fail} exit=${testRun.status}`)
if (!testsPassed) {
  console.error(testOutput.slice(-3000))
}

/* ---------------- 2. Frontend production build ---------------- */
banner('2/4 Frontend production build')
const buildRun = spawnSync('npm', ['run', 'build'], {
  cwd: FRONTEND,
  encoding: 'utf8',
  timeout: 180000
})
const buildOutput = `${buildRun.stdout || ''}${buildRun.stderr || ''}`
const modulesMatch = buildOutput.match(/(\d+) modules transformed/)
const buildOk = buildRun.status === 0
results.build = {
  ok: buildOk,
  modules: modulesMatch ? Number(modulesMatch[1]) : null,
  exitCode: buildRun.status
}
console.log(`frontend build: ok=${buildOk} modules=${results.build.modules} exit=${buildRun.status}`)
if (!buildOk) console.error(buildOutput.slice(-3000))

/* ---------------- 3. Live API smoke sequence ---------------- */
banner('3/4 Live API smoke (booted server, ephemeral port)')
const smokePort = 4577
const smokeDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'iips-smoke-'))
const serverProc = spawn(process.execPath, ['src/server.js'], {
  cwd: BACKEND,
  env: { ...process.env, PORT: String(smokePort), IIPS_DATA_DIR: smokeDataDir, NODE_ENV: 'test' },
  stdio: 'ignore'
})

const base = `http://127.0.0.1:${smokePort}/api/v1`
const smokeSteps = []
let smokeOk = true

async function waitForHealth(timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs
  while (Date.now() < deadline) {
    try {
      const res = await fetch(`${base}/health`)
      if (res.ok) return true
    } catch {
      /* server not up yet */
    }
    await new Promise((r) => setTimeout(r, 250))
  }
  return false
}

async function step(name, fn) {
  const t = Date.now()
  let ok = false
  let snippet = ''
  try {
    const out = await fn()
    ok = out.ok
    snippet = JSON.stringify(out.body ?? null)
  } catch (err) {
    snippet = String(err.message)
  }
  const duration = Date.now() - t
  smokeOk = smokeOk && ok
  smokeSteps.push({ name, ok, durationMs: duration, snippet: snippet.slice(0, 220) })
  console.log(`  ${ok ? 'PASS' : 'FAIL'}  ${name} (${duration} ms)`)
  return smokeSteps.at(-1)
}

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
  return { status: res.status, body: text ? JSON.parse(text) : null }
}

try {
  const healthy = await waitForHealth()
  if (!healthy) throw new Error(`server did not become healthy on port ${smokePort}`)

  await step('GET /health (public, seeded 8 projects)', async () => {
    const r = await call('GET', '/health')
    return { ok: r.status === 200 && r.body?.status === 'ok' && r.body?.projects === 8, body: r.body }
  })

  await step('GET /projects without token -> 401 guard', async () => {
    const r = await call('GET', '/projects')
    return { ok: r.status === 401 && r.body?.error?.code === 'NO_TOKEN', body: r.body }
  })

  let token = null
  await step('POST /auth/login (seeded demo investor)', async () => {
    const r = await call('POST', '/auth/login', {
      body: { email: 'demo@shasta.ir', password: 'Demo1234!' }
    })
    token = r.body?.token
    return { ok: r.status === 200 && !!token && r.body?.user?.role === 'investor', body: { user: r.body?.user } }
  })

  await step('GET /projects (authenticated catalog, 8 records)', async () => {
    const r = await call('GET', '/projects', { token })
    return { ok: r.status === 200 && r.body?.count === 8, body: { count: r.body?.count, first: r.body?.projects?.[0]?.name } }
  })

  await step('POST /feasibility (NPV/IRR/payback on prj-meh-01)', async () => {
    const r = await call('POST', '/feasibility', { token, body: { projectId: 'prj-meh-01' } })
    const b = r.body
    const ok =
      r.status === 200 &&
      Math.abs(b.annualRevenueMusd - 517.275) < 1e-6 &&
      Number.isFinite(b.npvMusd) &&
      b.irrPct > 0 &&
      b.discountedPaybackYears > 0
    return { ok, body: { npvMusd: b.npvMusd, irrPct: b.irrPct, payback: b.discountedPaybackYears } }
  })

  await step('GET /market/prices (deterministic methanol series)', async () => {
    const a = await call('GET', '/market/prices?product=methanol&months=24&seed=42', { token })
    const b = await call('GET', '/market/prices?product=methanol&months=24&seed=42', { token })
    const equal = JSON.stringify(a.body) === JSON.stringify(b.body)
    return {
      ok: a.status === 200 && equal && a.body?.series?.length === 24,
      body: { months: a.body?.meta?.months, last: a.body?.series?.at(-1) }
    }
  })

  await step('Watchlist add/list/remove round-trip', async () => {
    const add = await call('POST', '/watchlist', { token, body: { projectId: 'prj-gme-01' } })
    const list = await call('GET', '/watchlist', { token })
    const del = await call('DELETE', '/watchlist/prj-gme-01', { token })
    return {
      ok: add.status === 201 && list.status === 200 && list.body?.count === 1 && del.status === 204,
      body: { added: add.body?.projectIds, removed: del.status }
    }
  })
} catch (err) {
  smokeOk = false
  console.error('smoke aborted:', err.message)
} finally {
  serverProc.kill('SIGTERM')
  await new Promise((r) => setTimeout(r, 300))
  if (!serverProc.killed) serverProc.kill('SIGKILL')
}
results.smoke = { ok: smokeOk, steps: smokeSteps }

/* ---------------- 4. Generate docs/VALIDATION.md ---------------- */
banner('4/4 Generate docs/VALIDATION.md')
const allOk = results.tests.ok && results.build.ok && results.smoke.ok
const iso = (d) => d.toISOString().replace('T', ' ').slice(0, 19) + ' UTC'

const matrix = [
  ['FR-FEA-04', 'Engine known values (NPV/IRR/payback/ROI)', 'backend unit — feasibility.test.js', results.tests.ok],
  ['FR-AUTH primitives', 'scrypt hashing, HS256 sign/verify, expiry, tamper', 'backend unit — auth.security.test.js', results.tests.ok],
  ['FR-SYS-01', 'Public health endpoint', 'backend integration — api.integration.test.js + smoke', results.tests.ok && results.smoke.ok],
  ['FR-AUTH-01..04', 'Register/login/me/bearer guard, 401/409/400 semantics', 'backend integration + smoke', results.tests.ok && results.smoke.ok],
  ['FR-PROJ-01..03', 'Catalog list, filters, detail, 404, mandatory TRL', 'backend integration + smoke', results.tests.ok && results.smoke.ok],
  ['FR-FEA-01..03', 'Deterministic engine, defaults 18%/base price, bounds rejection', 'backend integration + smoke', results.tests.ok && results.smoke.ok],
  ['FR-MKT-01..02', 'Product meta, deterministic clamped series, 404', 'backend integration + smoke', results.tests.ok && results.smoke.ok],
  ['FR-WATCH-01..03', 'Watchlist add/list/remove, per-user scope, conflicts', 'backend integration + smoke', results.tests.ok && results.smoke.ok],
  ['BR-04/05/06 (UI)', 'Dashboard, TRL badges, market strip, feasibility UI, watchlist UI', 'frontend production build', results.build.ok],
  ['BR-10 / FR-VAL-02', 'Generated validation evidence (this report)', 'validate-trl4.mjs', allOk]
]

const checklist = [
  ['Backend unit + integration suites green', results.tests.ok, `${results.tests.pass} passed / ${results.tests.fail} failed`],
  ['Frontend production build succeeds', results.build.ok, `${results.build.modules ?? '?'} modules transformed`],
  ['Live smoke: health -> auth -> catalog -> feasibility -> market -> watchlist', results.smoke.ok, `${smokeSteps.filter((s) => s.ok).length}/${smokeSteps.length} steps passed`],
  ['Requirement traceability matrix complete (BR -> FR -> test)', matrix.every((m) => m[3]), `${matrix.length} mappings`],
  ['Validation report generated into docs/VALIDATION.md', true, REPORT]
]

const md = []
md.push('# TRL 4 Laboratory Validation Report')
md.push('')
md.push('**Product:** InnoInvest Petrochemical — Shasta (IIPS)')
md.push('')
md.push('| Field | Value |')
md.push('|---|---|')
md.push(`| Run date | ${iso(startedAt)} |`)
md.push(`| Environment | ${os.type()} ${os.release()} · ${os.arch()} · Node.js ${process.version} |`)
md.push(`| Backend | Express ${JSON.parse(fs.readFileSync(path.join(BACKEND, 'package.json'))).dependencies.express} · ESM · JSON PoC store |`)
md.push(`| Total pipeline duration | ${((Date.now() - t0) / 1000).toFixed(1)} s |`)
md.push(`| Overall verdict | **${allOk ? 'TRL 4 EXIT CRITERIA MET' : 'FAILED — DO NOT SHIP'}** |`)
md.push('')
md.push('---')
md.push('')
md.push('## 1. Suite results')
md.push('')
md.push('| Gate | Result | Detail |')
md.push('|---|---|---|')
md.push(`| Backend unit + integration (node:test) | ${results.tests.ok ? 'PASS' : 'FAIL'} | ${results.tests.pass} passed, ${results.tests.fail} failed |`)
md.push(`| Frontend production build (vite) | ${results.build.ok ? 'PASS' : 'FAIL'} | ${results.build.modules ?? '?'} modules transformed |`)
md.push(`| Live API smoke sequence | ${results.smoke.ok ? 'PASS' : 'FAIL'} | ${smokeSteps.filter((s) => s.ok).length}/${smokeSteps.length} steps |`)
md.push('')
md.push('## 2. Live smoke transcript')
md.push('')
md.push('Server booted on an ephemeral port with a fresh seeded store; every step ran over real HTTP.')
md.push('')
md.push('| # | Step | Result | Latency | Response excerpt |')
md.push('|---|---|---|---|---|')
smokeSteps.forEach((s, i) => {
  md.push(`| ${i + 1} | \`${s.name}\` | ${s.ok ? 'PASS' : 'FAIL'} | ${s.durationMs} ms | \`${s.snippet}\` |`)
})
md.push('')
md.push('## 3. Requirement traceability matrix')
md.push('')
md.push('| Requirement | Description | Evidence | Green |')
md.push('|---|---|---|---|')
for (const [id, desc, evidence, ok] of matrix) {
  md.push(`| ${id} | ${desc} | ${evidence} | ${ok ? 'yes' : 'NO'} |`)
}
md.push('')
md.push('## 4. TRL 4 exit criteria (SRS section 8)')
md.push('')
md.push('| Criterion | Status | Evidence |')
md.push('|---|---|---|')
for (const [crit, ok, detail] of checklist) {
  md.push(`| ${crit} | ${ok ? 'MET' : 'NOT MET'} | ${detail} |`)
}
md.push('')
md.push('## 5. TRL 4 statement')
md.push('')
if (allOk) {
  md.push(
    'All TRL 4 exit criteria are met in this run: the feasibility engine is validated against known analytical values (unit level), the complete API surface is validated end-to-end over real HTTP (integration level), and the integrated system — authentication, catalog, engine, market context, watchlist — is demonstrated live in a controlled laboratory environment (smoke level). The user interface compiles to a production bundle. Accordingly, **InnoInvest Petrochemical — Shasta is declared at Technology Readiness Level 4** (lab validation of the integrated prototype), consistent with the BRS roadmap.'
  )
  md.push('')
  md.push('Known limitations of the lab scope (accepted at TRL 4, see BRS 5.2): JSON-file persistence instead of PostgreSQL, seeded deterministic market data instead of live feeds, no CI pipeline, no i18n. These are the TRL 5+ workplan.')
} else {
  md.push('One or more gates failed in this run — see the tables above. The TRL 4 statement is withheld until the pipeline is green.')
}
md.push('')
md.push('---')
md.push('')
md.push('_This report is machine-generated by `scripts/validate-trl4.mjs`. Re-run it any time with `node scripts/validate-trl4.mjs` from the repository root._')
md.push('')

fs.mkdirSync(path.dirname(REPORT), { recursive: true })
fs.writeFileSync(REPORT, md.join('\n'))
console.log(`report written: ${REPORT}`)

banner(`Result: ${allOk ? 'ALL GATES GREEN — TRL 4' : 'PIPELINE FAILED'}`)
process.exit(allOk ? 0 : 1)
