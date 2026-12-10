import { useState } from 'react'
import { useAuth } from '../context/AuthContext.jsx'
import { useCart } from '../context/CartContext.jsx'
import { formatPrice, maxQuantity, parseQuantity, placeOrder } from '../services/customer.js'

export default function CartPage() {
  const { user, accessToken, isRestoring } = useAuth()
  const { items, setQuantity, removeProduct, clearCart } = useCart()
  const [order, setOrder] = useState(null)
  const [error, setError] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const subtotal = items.reduce((sum, { product, quantity }) =>
    sum + Number(product.price) * (parseQuantity(quantity) ?? 0), 0)
  const hasInvalidQuantity = items.some(({ quantity }) => parseQuantity(quantity) === null)
  const isCustomer = user?.role === 'customer'

  async function checkout(event) {
    event.preventDefault()
    if (!isCustomer || isSubmitting) return
    setError('')
    setIsSubmitting(true)
    try {
      const result = await placeOrder(items, accessToken)
      setOrder(result)
      clearCart()
    } catch (failure) {
      setError(failure.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section aria-labelledby="cart-title">
      <h1 className="shop-title" id="cart-title">Your cart</h1>
      {order && (
        <p className="auth-notice" role="status">
          Order #{order.id} placed successfully. Total: {formatPrice(order.total_amount)}.{' '}
          <a href="/orders/">View order history</a>
        </p>
      )}
      {!items.length ? (
        <p>{!order && 'Your cart is empty. '}<a href="/catalog/">Browse groceries</a></p>
      ) : (
        <form className="cart-panel" onSubmit={checkout}>
          <ul className="cart-items">
            {items.map(({ product, quantity }) => {
              const invalid = parseQuantity(quantity) === null
              return (
                <li className="cart-item" key={product.id}>
                  <div>
                    <a href={`/product/?id=${product.id}`}>{product.name}</a>
                    <div className="field-hint">{product.unit} · {formatPrice(product.price)}</div>
                  </div>
                  <label>
                    Quantity
                    <input
                      type="number"
                      min="1"
                      max={maxQuantity}
                      step="1"
                      required
                      value={quantity}
                      disabled={isSubmitting}
                      aria-label={`Quantity for ${product.name}`}
                      aria-invalid={invalid}
                      onChange={(event) => setQuantity(product.id, event.target.value)}
                    />
                  </label>
                  <button
                    className="text-button"
                    type="button"
                    disabled={isSubmitting}
                    aria-label={`Remove ${product.name}`}
                    onClick={() => removeProduct(product.id)}
                  >
                    Remove
                  </button>
                </li>
              )
            })}
          </ul>
          {hasInvalidQuantity ? (
            <p role="status">Enter a valid whole-number quantity for every item.</p>
          ) : (
            <p><strong>Estimated subtotal: {formatPrice(subtotal)}</strong></p>
          )}
          <p className="field-hint">The server confirms stock and calculates the final total at checkout.</p>
          {error && <p className="auth-error" role="alert">{error}</p>}
          {isRestoring ? (
            <p role="status">Checking your session…</p>
          ) : isCustomer ? (
            <button type="submit" className="auth-button" disabled={isSubmitting || hasInvalidQuantity}>
              {isSubmitting ? 'Placing order…' : 'Place order'}
            </button>
          ) : user ? (
            <p>Checkout requires a customer account.</p>
          ) : <p><a href="/login/?next=checkout">Sign in as a customer</a> to check out.</p>}
        </form>
      )}
    </section>
  )
}
