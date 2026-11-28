import fs from 'node:fs'
import path from 'node:path'
import { config } from './config.js'
import { seedState } from './seed.js'

const dbPath = () => path.join(config.dataDir, config.dbFileName)

let state = null

export function loadDb() {
  if (state) return state
  fs.mkdirSync(config.dataDir, { recursive: true })
  const file = dbPath()
  if (fs.existsSync(file)) {
    try {
      state = JSON.parse(fs.readFileSync(file, 'utf8'))
    } catch (err) {
      // Fail fast on corruption rather than silently reseeding (NFR-3).
      throw new Error(`PoC store at ${file} is not valid JSON: ${err.message}`)
    }
  } else {
    state = seedState()
    persist()
  }
  return state
}

export function persist() {
  const file = dbPath()
  fs.mkdirSync(config.dataDir, { recursive: true })
  const tmp = `${file}.tmp`
  fs.writeFileSync(tmp, JSON.stringify(state, null, 2))
  fs.renameSync(tmp, file) // atomic swap (NFR-3)
}

export function resetDb() {
  state = seedState()
  persist()
  return state
}
