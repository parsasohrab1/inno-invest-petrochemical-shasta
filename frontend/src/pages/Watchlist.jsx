import { useEffect, useState } from 'react'
import { api } from '../api.js'
import ProjectCard from '../components/ProjectCard.jsx'

export default function Watchlist() {
  const [items, setItems] = useState([])
  const [error, setError] = useState('')

  async function load() {
    try {
      const d = await api('/watchlist')
      setItems(d.projects)
    } catch (e) {
      setError(e.message)
    }
  }

  useEffect(() => {
    load()
  }, [])

  async function remove(projectId) {
    try {
      await api(`/watchlist/${projectId}`, { method: 'DELETE' })
      setItems((items) => items.filter((p) => p.id !== projectId))
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <>
      <h1 className="page-title">My watchlist</h1>
      <p className="page-sub">Opportunities you are tracking — private to your account (FR-WATCH-02)</p>
      {error && <div className="form-error">{error}</div>}
      {items.length === 0 ? (
        <div className="empty-state">
          Your watchlist is empty. Open a project from the <a href="#/">dashboard</a> and press “Add to watchlist”.
        </div>
      ) : (
        <div className="grid">
          {items.map((p) => (
            <div key={p.id} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              <ProjectCard project={p} />
              <button className="btn btn-danger" onClick={() => remove(p.id)}>
                Remove from watchlist
              </button>
            </div>
          ))}
        </div>
      )}
    </>
  )
}
