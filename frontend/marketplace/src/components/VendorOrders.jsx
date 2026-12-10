import { useState } from 'react'
import { formatPrice } from '../services/customer.js'
import { changeVendorOrderStatus, orderStatuses } from '../services/vendor.js'

function VendorOrder({ order, productNames, accessToken }) {
  const [status, setStatus] = useState(order.status)
  const [selected, setSelected] = useState(order.status)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    setError('')
    setMessage('')
    setSaving(true)
    try {
      const updated = await changeVendorOrderStatus(order.order_id, selected, accessToken)
      setStatus(updated.status)
      setSelected(updated.status)
      setMessage('Order status updated.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <li className="vendor-panel">
      <div className="vendor-heading">
        <h3>Order #{order.order_id}</h3>
        <span className="order-status">{status}</span>
      </div>
      <p>Customer #{order.customer_id} · <time dateTime={order.created_at}>{new Date(order.created_at).toLocaleString()}</time></p>
      <ul className="vendor-order-items">
        {order.items.map((item) => (
          <li key={item.id}>
            <span>{productNames.get(item.product_id) ?? `Product #${item.product_id}`}</span>
            <span>{item.quantity} × {formatPrice(item.unit_price)}</span>
            <strong>{formatPrice(item.subtotal)}</strong>
          </li>
        ))}
      </ul>
      <p><strong>Your subtotal: {formatPrice(order.vendor_total)}</strong></p>
      <form className="auth-form vendor-status-form" onSubmit={submit}>
        <label>
          Order status
          <select value={selected} onChange={(event) => setSelected(event.target.value)} disabled={saving}>
            {orderStatuses.map((value) => (
              <option key={value} value={value}>{value[0].toUpperCase() + value.slice(1)}</option>
            ))}
          </select>
        </label>
        <button className="auth-button" type="submit" disabled={saving || selected === status}>
          {saving ? 'Updating…' : 'Update status'}
        </button>
      </form>
      <p className="field-hint">Status changes apply to the whole customer order.</p>
      {message && <p className="auth-notice" role="status">{message}</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
    </li>
  )
}

export default function VendorOrders({ orders, products, accessToken }) {
  const productNames = new Map(products.map((product) => [product.id, product.name]))

  return (
    <section aria-labelledby="vendor-orders-title">
      <h2 id="vendor-orders-title">Your customer orders</h2>
      {orders.length === 0 && <p>Orders containing your products will appear here.</p>}
      <ul className="order-list">
        {orders.map((order) => (
          <VendorOrder key={order.order_id} order={order} productNames={productNames} accessToken={accessToken} />
        ))}
      </ul>
    </section>
  )
}
