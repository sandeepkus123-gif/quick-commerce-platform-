import { useState } from 'react'
import ProductImage from '../components/ProductImage.jsx'
import { useCart } from '../context/CartContext.jsx'
import { formatPrice } from '../services/customer.js'
import useApiData from '../services/useApiData.js'

export default function ProductPage() {
  const id = new URLSearchParams(window.location.search).get('id') ?? ''
  const validId = /^\d+$/.test(id) && Number.isSafeInteger(Number(id)) && Number(id) > 0
  const { data: product, loading, error } = useApiData(validId ? `/customer/products/${id}` : null)
  const { addProduct } = useCart()
  const [added, setAdded] = useState(false)

  function addToCart() {
    addProduct(product)
    setAdded(true)
  }

  return (
    <section aria-label="Product details">
      <a className="shop-back" href="/catalog/">← Back to groceries</a>
      {!validId && <p className="auth-error" role="alert">Choose a product from the catalog.</p>}
      {loading && <p role="status">Loading product…</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
      {product && (
        <article className="product-detail">
          <ProductImage product={product} />
          <div className="product-detail-body">
            <h1 className="shop-title">{product.name}</h1>
            <p>{product.description || 'No description available.'}</p>
            <p>{product.unit} · <strong>{formatPrice(product.price)}</strong></p>
            <button className="auth-button" type="button" onClick={addToCart}>Add to cart</button>
            {added && <p role="status">Added to cart. <a href="/cart/">View cart</a></p>}
          </div>
        </article>
      )}
    </section>
  )
}
