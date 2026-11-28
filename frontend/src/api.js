const API = import.meta.env.VITE_API_BASE || '/api/v1'

let token = localStorage.getItem('iips_token') || null

export function setToken(value) {
  token = value
  if (value) localStorage.setItem('iips_token', value)
  else localStorage.removeItem('iips_token')
}

export function getToken() {
  return token
}

export async function api(path, { method = 'GET', body } = {}) {
  const res = await fetch(`${API}${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    body: body === undefined ? undefined : JSON.stringify(body)
  })
  const text = await res.text()
  let data = null
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    data = null
  }
  if (!res.ok) {
    const err = new Error(data?.error?.message || `HTTP ${res.status}`)
    err.code = data?.error?.code || 'HTTP_ERROR'
    err.status = res.status
    err.details = data?.error?.details || []
    throw err
  }
  return data
}
