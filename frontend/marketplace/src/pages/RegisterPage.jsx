import { useState } from 'react'
import PageRedirect from '../components/PageRedirect.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import AuthLayout from '../layouts/AuthLayout.jsx'
import { apiRequest } from '../services/api.js'

export default function RegisterPage() {
  const { user, isRestoring } = useAuth()
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (user) return <PageRedirect to="/account/">Continue to your account</PageRedirect>

  async function handleSubmit(event) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    const password = form.get('password')
    setError('')

    if (new TextEncoder().encode(password).length > 72) {
      setError('Use a password of at most 72 UTF-8 bytes. Some characters use more than one byte.')
      return
    }

    setIsSubmitting(true)
    try {
      await apiRequest('/auth/register', {
        method: 'POST',
        body: { full_name: form.get('full_name').trim(), email: form.get('email').trim(), password },
      })
      window.location.replace('/login/?registered=1')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <AuthLayout title="Create a customer account">
      {error && <p className="auth-error" role="alert">{error}</p>}
      <form className="auth-form" onSubmit={handleSubmit}>
        <label>
          Full name
          <input name="full_name" autoComplete="name" minLength={2} maxLength={100} required />
        </label>
        <label>
          Email
          <input type="email" name="email" autoComplete="username" required />
        </label>
        <label>
          Password
          <input type="password" name="password" autoComplete="new-password" minLength={8} required />
          <span className="field-hint">At least 8 characters and at most 72 UTF-8 bytes.</span>
        </label>
        <button className="auth-button" type="submit" disabled={isSubmitting}>
          {isSubmitting ? 'Creating account…' : 'Create account'}
        </button>
      </form>
      <p className="auth-switch">Already registered? <a href="/login/">Sign in</a></p>
    </AuthLayout>
  )
}
