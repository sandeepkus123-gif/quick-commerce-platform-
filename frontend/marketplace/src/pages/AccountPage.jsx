import PageRedirect from '../components/PageRedirect.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import AuthLayout from '../layouts/AuthLayout.jsx'

export default function AccountPage() {
  const { user, isRestoring } = useAuth()

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (!user) return <PageRedirect to="/login/">Sign in to view your account</PageRedirect>

  return (
    <AuthLayout title="Your account">
      <dl className="account-details">
        <dt>Full name</dt>
        <dd>{user.full_name}</dd>
        <dt>Email</dt>
        <dd>{user.email}</dd>
        <dt>Account role</dt>
        <dd className="account-role">{user.role}</dd>
      </dl>
    </AuthLayout>
  )
}
