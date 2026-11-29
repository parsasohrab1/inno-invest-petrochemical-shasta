import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { api, getToken, setToken } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    let cancelled = false
    async function bootstrap() {
      if (getToken()) {
        try {
          const { user: me } = await api('/auth/me')
          if (!cancelled) setUser(me)
        } catch {
          setToken(null)
        }
      }
      if (!cancelled) setReady(true)
    }
    bootstrap()
    return () => {
      cancelled = true
    }
  }, [])

  const value = useMemo(
    () => ({
      user,
      ready,
      async login(email, password) {
        const data = await api('/auth/login', { method: 'POST', body: { email, password } })
        setToken(data.token)
        setUser(data.user)
        return data.user
      },
      async register(email, password, displayName) {
        const data = await api('/auth/register', {
          method: 'POST',
          body: { email, password, displayName }
        })
        setToken(data.token)
        setUser(data.user)
        return data.user
      },
      logout() {
        setToken(null)
        setUser(null)
        window.location.hash = '#/login'
      }
    }),
    [user, ready]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  return useContext(AuthContext)
}
