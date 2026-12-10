import PageRedirect from '../components/PageRedirect.jsx'
import { AdminCategories, AdminOrders, AdminProducts, AdminVendors } from '../components/AdminSections.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import useApiData from '../services/useApiData.js'

const views = {
  vendors: { label: 'Vendors', Page: AdminVendors },
  products: { label: 'Products', Page: AdminProducts },
  categories: { label: 'Categories', Page: AdminCategories },
  orders: { label: 'Orders', Page: AdminOrders },
}

export default function AdminPage() {
  const { user, accessToken, isRestoring } = useAuth()

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (!user) return <PageRedirect to="/login/?next=admin">Sign in to open the admin workspace</PageRedirect>
  if (user.role !== 'admin') return <p className="auth-error" role="alert">This workspace requires an admin account.</p>

  const requestedView = new URLSearchParams(window.location.search).get('view')
  const view = Object.hasOwn(views, requestedView) ? requestedView : null

  return (
    <section aria-labelledby="admin-title">
      <h1 className="shop-title" id="admin-title">Admin workspace</h1>
      <nav className="vendor-nav" aria-label="Admin management">
        <a href="/admin/" aria-current={!view ? 'page' : undefined}>Overview</a>
        {Object.entries(views).map(([key, { label }]) => (
          <a key={key} href={`/admin/?view=${key}`} aria-current={view === key ? 'page' : undefined}>{label}</a>
        ))}
      </nav>
      {view ? <AdminList view={view} accessToken={accessToken} /> : <AdminOverview accessToken={accessToken} />}
    </section>
  )
}

function AdminList({ view, accessToken }) {
  const { data, loading, error } = useApiData(`/admin/${view}`, accessToken)
  const { label, Page } = views[view]

  if (loading) return <p role="status">Loading {label.toLowerCase()}…</p>
  if (error) return <p className="auth-error" role="alert">{error}</p>
  if (!data) return null

  return <Page records={data} accessToken={accessToken} />
}

function AdminOverview({ accessToken }) {
  const vendors = useApiData('/admin/vendors', accessToken)
  const products = useApiData('/admin/products', accessToken)
  const categories = useApiData('/admin/categories', accessToken)
  const orders = useApiData('/admin/orders', accessToken)
  const summary = [
    { label: 'Vendors', path: 'vendors', request: vendors, detail: vendors.data && `${vendors.data.filter((item) => item.status === 'pending').length} pending approval` },
    { label: 'Products', path: 'products', request: products, detail: products.data && `${products.data.filter((item) => item.is_active).length} active` },
    { label: 'Categories', path: 'categories', request: categories },
    { label: 'Orders', path: 'orders', request: orders },
  ]

  return (
    <dl className="product-grid vendor-counts">
      {summary.map(({ label, path, request, detail }) => (
        <div className="admin-panel" key={path}>
          <dt><a href={`/admin/?view=${path}`}>{label}</a></dt>
          {request.loading ? <dd role="status">Loading…</dd> : request.error ? (
            <dd className="field-hint" role="alert">{request.error}</dd>
          ) : <dd>{request.data?.length ?? '—'}</dd>}
          {detail && <dd className="field-hint">{detail}</dd>}
        </div>
      ))}
    </dl>
  )
}
