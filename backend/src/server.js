import { createApp } from './app.js'
import { config } from './config.js'
import { loadDb } from './db.js'

loadDb()

const app = createApp()
app.listen(config.port, () => {
  console.log(
    `[iips-backend] listening on http://localhost:${config.port} (env=${config.env}, data=${config.dataDir})`
  )
})
