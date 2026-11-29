import { useState } from 'react'
import { useAuth } from '../auth.jsx'
import { navigate } from '../hooks.js'

export default function Login() {
  const { login, register } = useAuth()
  const [mode, setMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [displayName, setDisplayName] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setBusy(true)
    setError('')
    try {
      if (mode === 'login') await login(email, password)
      else await register(email, password, displayName)
      navigate('#/')
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  function fillDemo() {
    setMode('login')
    setEmail('demo@shasta.ir')
    setPassword('Demo1234!')
  }

  return (
    <div className="auth-wrap">
      <div className="card">
        <div className="auth-tabs">
          <button type="button" className={mode === 'login' ? 'active' : ''} onClick={() => setMode('login')}>
            Sign in
          </button>
          <button type="button" className={mode === 'register' ? 'active' : ''} onClick={() => setMode('register')}>
            Register
          </button>
        </div>
        <form onSubmit={submit}>
          {mode === 'register' && (
            <div className="field" style={{ marginBottom: 12 }}>
              <label>Display name</label>
              <input className="input" value={displayName} onChange={(e) => setDisplayName(e.target.value)} placeholder="e.g. Sara Mohammadi" />
            </div>
          )}
          <div className="field" style={{ marginBottom: 12 }}>
            <label>Email</label>
            <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@shasta.ir" required />
          </div>
          <div className="field" style={{ marginBottom: 12 }}>
            <label>Password {mode === 'register' && '(min 8 characters)'}</label>
            <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required />
          </div>
          <button className="btn" type="submit" disabled={busy} style={{ width: '100%' }}>
            {busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create investor account'}
          </button>
          <div className="form-error">{error}</div>
        </form>
        <div className="demo-hint">
          Lab demo accounts (TRL 4 instance):
          <div style={{ marginTop: 4 }}>
            investor <code>demo@shasta.ir / Demo1234!</code>
          </div>
          <div>
            analyst <code>analyst@shasta.ir / Analyst1234!</code>
          </div>
          <button type="button" className="btn btn-ghost" style={{ marginTop: 8 }} onClick={fillDemo}>
            Fill investor demo
          </button>
        </div>
      </div>
    </div>
  )
}
