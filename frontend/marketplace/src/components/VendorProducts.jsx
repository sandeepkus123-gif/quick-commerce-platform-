import { useState } from 'react'
import ProductImage from './ProductImage.jsx'
import { formatPrice, maxQuantity } from '../services/customer.js'
import { deleteVendorProduct, saveVendorProduct, saveVendorStock } from '../services/vendor.js'

function ProductForm({ product, accessToken, onSave, onCancel }) {
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    setSaving(true)
    setError('')
    try {
      onSave(await saveVendorProduct(fields, accessToken, product?.id))
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <section className="vendor-panel" aria-labelledby="vendor-product-form">
      <h2 id="vendor-product-form">{product ? 'Edit product' : 'Add product'}</h2>
      {error && <p className="auth-error" role="alert">{error}</p>}
      <form className="auth-form vendor-fields" onSubmit={submit}>
        <label>Product name<input name="name" defaultValue={product?.name} minLength={2} maxLength={200} required /></label>
        <label>Brand <span className="field-hint">Optional</span><input name="brand" defaultValue={product?.brand ?? ''} maxLength={100} /></label>
        <label>
          Category ID
          <input name="category_id" type="number" defaultValue={product?.category_id} min="1" max={maxQuantity} step="1" required />
          <span className="field-hint">Use the ID of an existing category.</span>
        </label>
        <label>Pack size<input name="unit" defaultValue={product?.unit} maxLength={50} placeholder="500 ml" required /></label>
        <label>Price (₹)<input name="price" inputMode="decimal" defaultValue={product?.price} required /></label>
        <label>
          Image URL <span className="field-hint">Optional</span>
          <input name="image_url" defaultValue={product?.image_url ?? ''} maxLength={500} />
        </label>
        <label className="vendor-full">
          Description <span className="field-hint">Optional</span>
          <textarea name="description" defaultValue={product?.description ?? ''} rows={3} />
        </label>
        <div className="vendor-actions vendor-full">
          <button className="auth-button" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save product'}</button>
          <button className="text-button" type="button" onClick={onCancel} disabled={saving}>Cancel</button>
        </div>
      </form>
    </section>
  )
}

function StockForm({ product, accessToken }) {
  const [quantity, setQuantity] = useState('')
  const [saved, setSaved] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    setError('')
    setSaving(true)
    try {
      const inventory = await saveVendorStock(product.id, quantity, accessToken)
      setSaved(inventory.quantity)
      setQuantity(String(inventory.quantity))
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <form className="auth-form" onSubmit={submit}>
      <label>
        Stock quantity
        <input
          type="number" min="0" max={maxQuantity} step="1" required
          value={quantity} onChange={(event) => setQuantity(event.target.value)}
        />
        {saved === null && <span className="field-hint">Enter the new total. Current stock is unavailable before saving.</span>}
      </label>
      <button className="auth-button" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Set stock'}</button>
      {saved !== null && <p role="status">Last saved stock: {saved}.</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
    </form>
  )
}

export default function VendorProducts({ initialProducts, accessToken }) {
  const [products, setProducts] = useState(initialProducts)
  const [editing, setEditing] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const [deleting, setDeleting] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  function saveProduct(product) {
    setProducts((current) => [
      ...current.filter((item) => item.id !== product.id),
      product,
    ].sort((first, second) => first.name.localeCompare(second.name)))
    setShowForm(false)
    setMessage(editing ? 'Product updated.' : 'Product added.')
  }

  async function removeProduct(product) {
    if (!window.confirm(`Delete ${product.name}?`)) return
    setMessage('')
    setError('')
    setDeleting(true)
    try {
      await deleteVendorProduct(product.id, accessToken)
      setProducts((current) => current.filter((item) => item.id !== product.id))
      setMessage('Product deleted.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setDeleting(false)
    }
  }

  return (
    <section aria-labelledby="vendor-products-title">
      <div className="vendor-heading">
        <h2 id="vendor-products-title">Your products</h2>
        {!showForm && (
          <button className="auth-button" type="button" onClick={() => { setEditing(null); setShowForm(true) }}>
            Add product
          </button>
        )}
      </div>
      {message && <p className="auth-notice" role="status">{message}</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
      {showForm && (
        <ProductForm
          key={editing?.id ?? 'new'} product={editing} accessToken={accessToken}
          onSave={saveProduct} onCancel={() => setShowForm(false)}
        />
      )}
      {products.length === 0 && <p>You have no active products.</p>}
      <div className="product-grid">
        {products.map((product) => (
          <article className="product-card" key={product.id}>
            <ProductImage product={product} />
            <div className="product-card-body">
              <h2>{product.name}</h2>
              <p>{product.unit} · <strong>{formatPrice(product.price)}</strong></p>
              <div className="vendor-actions">
                <button className="text-button" type="button" disabled={showForm || deleting} onClick={() => { setEditing(product); setShowForm(true) }}>
                  Edit product
                </button>
                <button className="text-button" type="button" disabled={deleting || showForm} onClick={() => removeProduct(product)}>
                  Delete
                </button>
              </div>
              <StockForm product={product} accessToken={accessToken} />
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}
