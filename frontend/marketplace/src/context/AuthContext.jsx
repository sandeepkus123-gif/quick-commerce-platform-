import { createContext, useContext, useEffect, useState } from 'react'
import { apiRequest } from '../services/api.js'
import { useCart } from './CartContext.jsx'

const AuthContext = createContext(null)
const tokenKey = 'quick-commerce.access-token'

export function AuthProvider({ children }) {
  const { clearCart } = useCart()
  const [accessToken, setAccessToken] = useState(() => sessionStorage.getItem(tokenKey))
  const [user, setUser] = useState(null)
  const [isRestoring, setIsRestoring] = useState(Boolean(accessToken))
  const [sessionError, setSessionError] = useState('')

  useEffect(() => {
    const savedToken = sessionStorage.getItem(tokenKey)
    if (!savedToken) return

    const request = new AbortController()
    async function restoreSession() {
      try {
        const profile = await apiRequest('/auth/me', {
          accessToken: savedToken,
          signal: request.signal,
        })
        if (!request.signal.aborted) setUser(profile)
      } catch {
        if (request.signal.aborted) return
        sessionStorage.removeItem(tokenKey)
        setAccessToken(null)
        setSessionError('Your session could not be restored. Please sign in again.')
      } finally {
        if (!request.signal.aborted) setIsRestoring(false)
      }
    }

    restoreSession()
    return () => request.abort()
  }, [])

  async function login(credentials) {
    setSessionError('')
    const { access_token: token, token_type: tokenType } = await apiRequest('/auth/login', {
      method: 'POST',
      body: credentials,
    })
    if (typeof token !== 'string' || !token || tokenType !== 'bearer') {
      throw new Error('The server did not return a usable sign-in token.')
    }

    const profile = await apiRequest('/auth/me', { accessToken: token })
    sessionStorage.setItem(tokenKey, token)
    setAccessToken(token)
    setUser(profile)
    return profile
  }

  function logout() {
    clearCart()
    sessionStorage.removeItem(tokenKey)
    setAccessToken(null)
    setUser(null)
    setSessionError('')
  }

  async function refreshProfile() {
    const profile = await apiRequest('/auth/me', { accessToken })
    setUser(profile)
    return profile
  }

  return (
    <AuthContext.Provider value={{ accessToken, user, isRestoring, sessionError, login, logout, refreshProfile }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
