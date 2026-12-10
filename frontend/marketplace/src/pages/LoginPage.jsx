import { useState } from 'react'
import PageRedirect from '../components/PageRedirect.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import AuthLayout from '../layouts/AuthLayout.jsx'

function signInDestination(profile, next) {
  if (profile.role === 'admin' && next === 'admin') return '/admin/'
  if (profile.role === 'customer' && next === 'checkout') return '/cart/'
  if (profile.role === 'customer' && next === 'orders') return '/orders/'
  return '/account/'
}

export default function LoginPage() {
  const { login, user, isRestoring, sessionError } = useAuth()
  const params = new URLSearchParams(window.location.search)
  const registered = params.get('registered') === '1'
  const next = params.get('next')
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (user) return <PageRedirect to={signInDestination(user, next)}>Continue</PageRedirect>

  async function handleSubmit(event) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setError('')
    setIsSubmitting(true)
    try {
      const profile = await login({ email: form.get('email').trim(), password: form.get('password') })
      window.location.replace(signInDestination(profile, next))
    } catch (failure) {
      setError(failure.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <AuthLayout title="Sign in">
      {registered && <p className="auth-notice" role="status">Account created. You can sign in now.</p>}
      {(error || sessionError) && <p className="auth-error" role="alert">{error || sessionError}</p>}
      <form className="auth-form" onSubmit={handleSubmit}>
        <label>
          Email
          <input type="email" name="email" autoComplete="username" required />
        </label>
        <label>
          Password
          <input type="password" name="password" autoComplete="current-password" required />
        </label>
        <button className="auth-button" type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
      <p className="auth-switch">New here? <a href="/register/">Create a customer account</a></p>
    </AuthLayout>
  )
}
