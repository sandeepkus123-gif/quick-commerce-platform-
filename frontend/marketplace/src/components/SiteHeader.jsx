import { useAuth } from '../context/AuthContext.jsx'

const accountLabels = {
  customer: 'Customer account',
  vendor: 'Vendor account',
  admin: 'Admin account',
}

export default function SiteHeader() {
  const { user, isRestoring, logout } = useAuth()
  const currentPage = window.location.pathname

  function signOut() {
    logout()
    window.location.replace('/')
  }

  return (
    <header className="site-header">
      <a className="brand" href="/">
        <span className="brand-mark" aria-hidden="true" />
        Quick Commerce Platform
      </a>
      <nav className="account-nav" aria-label="Main navigation">
        <a href="/catalog/" aria-current={currentPage === '/catalog/' ? 'page' : undefined}>Groceries</a>
        <a href="/cart/" aria-current={currentPage === '/cart/' ? 'page' : undefined}>Cart</a>
        {user?.role === 'customer' && (
          <>
            <a href="/orders/" aria-current={currentPage === '/orders/' ? 'page' : undefined}>Orders</a>
            <a href="/vendor/register/" aria-current={currentPage === '/vendor/register/' ? 'page' : undefined}>
              Become a vendor
            </a>
          </>
        )}
        {user?.role === 'vendor' && (
          <a href="/vendor/" aria-current={currentPage === '/vendor/' ? 'page' : undefined}>Vendor workspace</a>
        )}
        {user?.role === 'admin' && (
          <a href="/admin/" aria-current={currentPage === '/admin/' ? 'page' : undefined}>Admin workspace</a>
        )}
        {isRestoring ? (
          <span role="status">Checking session…</span>
        ) : user ? (
          <>
            <a href="/account/" aria-current={currentPage === '/account/' ? 'page' : undefined}>
              {accountLabels[user.role] ?? 'Account'}
            </a>
            <button type="button" onClick={signOut}>Sign out</button>
          </>
        ) : (
          <>
            <a href="/login/" aria-current={currentPage === '/login/' ? 'page' : undefined}>Sign in</a>
            <a
              className="nav-register"
              href="/register/"
              aria-current={currentPage === '/register/' ? 'page' : undefined}
            >
              Create account
            </a>
          </>
        )}
      </nav>
    </header>
  )
}
