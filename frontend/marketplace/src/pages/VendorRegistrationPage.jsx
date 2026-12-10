import { useState } from 'react'
import PageRedirect from '../components/PageRedirect.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import AuthLayout from '../layouts/AuthLayout.jsx'
import { registerVendor } from '../services/vendor.js'

export default function VendorRegistrationPage() {
  const { user, accessToken, isRestoring, refreshProfile } = useAuth()
  const [application, setApplication] = useState(null)
  const [error, setError] = useState('')
  const [profileError, setProfileError] = useState('')
  const [saving, setSaving] = useState(false)

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (!user) return <PageRedirect to="/login/">Sign in to apply as a vendor</PageRedirect>
  if (application) {
    return (
      <AuthLayout title="Vendor application received">
        <p className="auth-notice" role="status">
          {application.store_name}: <strong>{application.status}</strong>.
        </p>
        {application.status === 'pending' && <p>Product and order management open after admin approval.</p>}
        {profileError && <p className="auth-error" role="alert">{profileError}</p>}
        <a href="/vendor/">Open vendor workspace</a>
      </AuthLayout>
    )
  }
  if (user.role === 'vendor') return <PageRedirect to="/vendor/">Open your vendor workspace</PageRedirect>
  if (user.role !== 'customer') return <p role="alert">Vendor registration requires a customer account.</p>

  async function submit(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    setError('')
    setSaving(true)
    try {
      const response = await registerVendor(fields, accessToken)
      setApplication(response)
      try {
        await refreshProfile()
      } catch {
        setProfileError('Your application was saved. Reload the page or sign in again to refresh your account.')
      }
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <AuthLayout title="Become a vendor">
      {error && <p className="auth-error" role="alert">{error}</p>}
      <form className="auth-form" onSubmit={submit}>
        <label>
          Store name
          <input name="store_name" minLength={2} maxLength={150} required />
        </label>
        <label>
          Description <span className="field-hint">Optional</span>
          <textarea name="description" maxLength={500} rows={4} />
        </label>
        <button className="auth-button" type="submit" disabled={saving}>
          {saving ? 'Submitting…' : 'Submit vendor application'}
        </button>
      </form>
    </AuthLayout>
  )
}
