import PageRedirect from '../components/PageRedirect.jsx'
import VendorOrders from '../components/VendorOrders.jsx'
import VendorProducts from '../components/VendorProducts.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import useApiData from '../services/useApiData.js'

export default function VendorPage() {
  const { user, accessToken, isRestoring } = useAuth()
  const isVendor = user?.role === 'vendor'
  const products = useApiData(isVendor ? '/products' : null, accessToken)
  const orders = useApiData(isVendor ? '/vendors/orders' : null, accessToken)
  const view = new URLSearchParams(window.location.search).get('view')

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (!user) return <PageRedirect to="/login/">Sign in to open the vendor workspace</PageRedirect>
  if (!isVendor) {
    return (
      <section>
        <h1 className="shop-title">Vendor workspace</h1>
        <p>This workspace requires a vendor account.</p>
        {user.role === 'customer' && <a href="/vendor/register/">Apply to become a vendor</a>}
      </section>
    )
  }
  if (products.status === 401 || orders.status === 401) {
    return <p role="alert">Your session is no longer valid. <a href="/login/">Sign in again</a>.</p>
  }
  if (orders.status === 404) return <p className="auth-error" role="alert">{orders.error}</p>
  if (products.status === 403 || orders.status === 403) {
    return (
      <section>
        <h1 className="shop-title">Vendor workspace</h1>
        <p className="auth-notice" role="status">Vendor approval required</p>
        <p>{products.status === 403 ? products.error : orders.error}</p>
        <p>If your application is pending, check back after an admin reviews it. Rejected applications cannot access this workspace.</p>
      </section>
    )
  }
  if (products.loading || orders.loading) return <p role="status">Loading vendor workspace…</p>
  if (products.error || orders.error) {
    return <p className="auth-error" role="alert">{products.error || orders.error}</p>
  }
  if (!products.data || !orders.data) return null

  return (
    <section aria-labelledby="vendor-title">
      <h1 className="shop-title" id="vendor-title">Vendor workspace</h1>
      <nav className="vendor-nav" aria-label="Vendor management">
        <a href="/vendor/" aria-current={!view ? 'page' : undefined}>Overview</a>
        <a href="/vendor/?view=products" aria-current={view === 'products' ? 'page' : undefined}>Products</a>
        <a href="/vendor/?view=orders" aria-current={view === 'orders' ? 'page' : undefined}>Customer orders</a>
      </nav>
      {view === 'products' ? (
        <VendorProducts initialProducts={products.data} accessToken={accessToken} />
      ) : view === 'orders' ? (
        <VendorOrders orders={orders.data} products={products.data} accessToken={accessToken} />
      ) : (
        <dl className="product-grid vendor-counts">
          <div className="vendor-panel">
            <dt>Active products</dt>
            <dd>{products.data.length}</dd>
          </div>
          <div className="vendor-panel">
            <dt>Customer orders</dt>
            <dd>{orders.data.length}</dd>
          </div>
          <div className="vendor-panel">
            <dt>Pending orders</dt>
            <dd>{orders.data.filter((order) => order.status === 'pending').length}</dd>
          </div>
        </dl>
      )}
    </section>
  )
}
