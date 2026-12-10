import PageRedirect from '../components/PageRedirect.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { formatPrice } from '../services/customer.js'
import useApiData from '../services/useApiData.js'

const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

export default function OrderHistoryPage() {
  const { user, accessToken, isRestoring } = useAuth()
  const orders = useApiData(user?.role === 'customer' ? '/customer/orders' : null, accessToken)

  if (isRestoring) return <p role="status">Checking your session…</p>
  if (!user) return <PageRedirect to="/login/?next=orders">Sign in to view your orders</PageRedirect>
  if (user.role !== 'customer') return <p role="alert">Order history requires a customer account.</p>

  return (
    <section aria-labelledby="orders-title">
      <h1 className="shop-title" id="orders-title">Order history</h1>
      {orders.loading && <p role="status">Loading orders…</p>}
      {orders.error && <p className="auth-error" role="alert">{orders.error}</p>}
      {orders.data?.length === 0 && <p>You have no orders yet. <a href="/catalog/">Browse groceries</a>.</p>}
      {orders.data?.length > 0 && (
        <ul className="order-list">
          {orders.data.map((order) => (
            <li className="order-summary" key={order.id}>
              <div>
                <h2>Order #{order.id}</h2>
                <p>Placed <time dateTime={order.created_at}>{dateTime.format(new Date(order.created_at))}</time></p>
                <p>Updated <time dateTime={order.updated_at}>{dateTime.format(new Date(order.updated_at))}</time></p>
              </div>
              <div>
                <span className="order-status">{order.status}</span>
                <p><strong>{formatPrice(order.total_amount)}</strong></p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
