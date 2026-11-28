import { useEffect, useState } from 'react'
import { navigate, useHashRoute } from './hooks.js'
import { useAuth } from './auth.jsx'
import Layout from './components/Layout.jsx'
import Login from './pages/Login.jsx'
import Dashboard from './pages/Dashboard.jsx'
import ProjectDetail from './pages/ProjectDetail.jsx'
import Watchlist from './pages/Watchlist.jsx'

export default function App() {
  const { user, ready } = useAuth()
  const hash = useHashRoute()
  const [section, param] = (hash || '#/').replace(/^#\/?/, '').split('/')

  useEffect(() => {
    if (ready && !user && section !== 'login') {
      navigate('#/login')
    }
  }, [ready, user, section])

  if (!ready) return <div className="loading">Loading…</div>

  if (!user || section === 'login') {
    return (
      <Layout>
        <Login />
      </Layout>
    )
  }

  let page
  if (section === 'project' && param) page = <ProjectDetail projectId={param} />
  else if (section === 'watchlist') page = <Watchlist />
  else page = <Dashboard />

  return <Layout>{page}</Layout>
}
