import { useAuth } from '../auth.jsx'
import { navigate, parseHash, useHashRoute } from '../hooks.js'

export default function Layout({ children }) {
  const { user, logout } = useAuth()
  const hash = useHashRoute()
  const [section] = parseHash(hash)

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            <span className="brand-logo">II</span>
            <span>
              <span className="brand-name">InnoInvest Petrochemical</span>
              <span className="brand-sub"> · Shasta investment desk (TRL 4)</span>
            </span>
          </div>
          <nav className="topnav">
            <a href="#/" className={!section ? 'active' : ''}>Dashboard</a>
            <a href="#/watchlist" className={section === 'watchlist' ? 'active' : ''}>Watchlist</a>
          </nav>
          <div className="topbar-right">
            {user ? (
              <>
                <span className="user-chip">
                  <span className="avatar">{user.displayName?.slice(0, 1).toUpperCase()}</span>
                  {user.displayName}
                  <span className="role-tag">{user.role}</span>
                </span>
                <button className="btn btn-ghost" onClick={logout}>Logout</button>
              </>
            ) : (
              <button className="btn" onClick={() => navigate('#/login')}>Sign in</button>
            )}
          </div>
        </div>
      </header>
      <main className="container">{children}</main>
    </>
  )
}
