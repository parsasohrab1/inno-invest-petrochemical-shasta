import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

export const config = {
  env: process.env.NODE_ENV || 'development',
  port: Number(process.env.PORT || 4600),
  jwtSecret: process.env.JWT_SECRET || 'iips-dev-secret-change-me-in-production',
  jwtTtlSeconds: 7 * 24 * 3600,
  dataDir: process.env.IIPS_DATA_DIR || path.resolve(__dirname, '../data'),
  dbFileName: 'db.json',
  corsOrigin: process.env.CORS_ORIGIN || '*'
}
