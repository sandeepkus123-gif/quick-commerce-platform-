import { useState } from 'react'
import {
  deleteAdminCategory,
  saveAdminCategory,
  updateProductVisibility,
  updateVendorApproval,
} from '../services/admin.js'
import { formatPrice } from '../services/customer.js'
import ProductImage from './ProductImage.jsx'

const dateTime = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' })

function AdminDate({ value }) {
  return <time dateTime={value}>{dateTime.format(new Date(value))}</time>
}

function AdminTable({ label, columns, children }) {
  return (
    <div className="admin-table-wrap">
      <table className="admin-table" aria-label={label}>
        <thead>
          <tr>{columns.map((column) => <th key={column} scope="col">{column}</th>)}</tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}

function Feedback({ message, error }) {
  return (
    <>
      {message && <p className="auth-notice" role="status">{message}</p>}
      {error && <p className="auth-error" role="alert">{error}</p>}
    </>
  )
}

function useAdminAction() {
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function run(action) {
    setMessage('')
    setError('')
    setSaving(true)
    try {
      setMessage(await action())
    } catch (failure) {
      setError(failure.message)
    } finally {
      setSaving(false)
    }
  }

  return { saving, message, error, run }
}

export function AdminVendors({ records, accessToken }) {
  const [vendors, setVendors] = useState(records)
  const { saving, message, error, run } = useAdminAction()

  function review(id, status) {
    run(async () => {
      const updated = await updateVendorApproval(id, status, accessToken)
      setVendors((current) => current.map((vendor) => vendor.id === id ? updated : vendor))
      return `${updated.store_name} is now ${updated.status}.`
    })
  }

  return (
    <section aria-labelledby="admin-vendors">
      <h2 id="admin-vendors">Vendors</h2>
      <Feedback message={message} error={error} />
      {vendors.length === 0 ? <p>No vendors have registered.</p> : (
        <AdminTable label="Registered vendors" columns={['Store', 'Account', 'Registered', 'Status', 'Actions']}>
          {vendors.map((vendor) => (
            <tr key={vendor.id}>
              <td>
                <strong>{vendor.store_name}</strong>
                {vendor.description && <div>{vendor.description}</div>}
              </td>
              <td>Vendor #{vendor.id}<div className="field-hint">User #{vendor.user_id}</div></td>
              <td><AdminDate value={vendor.created_at} /></td>
              <td><span className="order-status">{vendor.status}</span></td>
              <td>
                <div className="vendor-actions">
                  {vendor.status !== 'approved' && (
                    <button
                      type="button" className="text-button" disabled={saving}
                      onClick={() => review(vendor.id, 'approved')} aria-label={`Approve ${vendor.store_name}`}
                    >Approve</button>
                  )}
                  {vendor.status !== 'rejected' && (
                    <button
                      type="button" className="text-button" disabled={saving}
                      onClick={() => review(vendor.id, 'rejected')} aria-label={`Reject ${vendor.store_name}`}
                    >Reject</button>
                  )}
                </div>
              </td>
            </tr>
          ))}
        </AdminTable>
      )}
    </section>
  )
}

export function AdminProducts({ records, accessToken }) {
  const [products, setProducts] = useState(records)
  const { saving, message, error, run } = useAdminAction()

  function toggleVisibility(product) {
    run(async () => {
      const updated = await updateProductVisibility(product.id, !product.is_active, accessToken)
      setProducts((current) => current.map((item) => item.id === product.id ? updated : item))
      return `${updated.name} is now ${updated.is_active ? 'active' : 'inactive'}.`
    })
  }

  return (
    <section aria-labelledby="admin-products">
      <h2 id="admin-products">Products</h2>
      <Feedback message={message} error={error} />
      {products.length === 0 ? <p>No products found.</p> : (
        <AdminTable label="All products" columns={['Product', 'Vendor and category', 'Price', 'Visibility', 'Actions']}>
          {products.map((product) => (
            <tr key={product.id}>
              <td>
                <div className="admin-product">
                  <ProductImage product={product} />
                  <div>
                    <strong>{product.name}</strong>
                    <div className="field-hint">{product.brand ? `${product.brand} · ` : ''}{product.unit}</div>
                    {product.description && <div>{product.description}</div>}
                  </div>
                </div>
              </td>
              <td>Vendor #{product.vendor_id}<div className="field-hint">Category #{product.category_id}</div></td>
              <td>{formatPrice(product.price)}</td>
              <td><span className="order-status">{product.is_active ? 'Active' : 'Inactive'}</span></td>
              <td>
                <button
                  className="text-button" type="button" disabled={saving}
                  onClick={() => toggleVisibility(product)}
                  aria-label={`${product.is_active ? 'Deactivate' : 'Activate'} ${product.name}`}
                >{product.is_active ? 'Deactivate' : 'Activate'}</button>
              </td>
            </tr>
          ))}
        </AdminTable>
      )}
    </section>
  )
}

export function AdminCategories({ records, accessToken }) {
  const [categories, setCategories] = useState(records)
  const [editing, setEditing] = useState(null)
  const [showForm, setShowForm] = useState(false)
  const { saving, message, error, run } = useAdminAction()

  function openForm(category) {
    setEditing(category)
    setShowForm(true)
  }

  function save(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    run(async () => {
      const updated = await saveAdminCategory(fields, accessToken, editing?.id)
      setCategories((current) => [
        ...current.filter((category) => category.id !== updated.id),
        updated,
      ].sort((first, second) => first.name.localeCompare(second.name)))
      setShowForm(false)
      return editing ? 'Category updated.' : 'Category added.'
    })
  }

  function remove(category) {
    if (!window.confirm(`Delete ${category.name}?`)) return
    run(async () => {
      await deleteAdminCategory(category.id, accessToken)
      setCategories((current) => current.filter((item) => item.id !== category.id))
      return 'Category deleted.'
    })
  }

  return (
    <section aria-labelledby="admin-categories">
      <div className="vendor-heading">
        <h2 id="admin-categories">Categories</h2>
        {!showForm && (
          <button className="auth-button" type="button" disabled={saving} onClick={() => openForm(null)}>
            Add category
          </button>
        )}
      </div>
      <Feedback message={message} error={error} />
      {showForm && (
        <form className="auth-form admin-panel admin-category-form" key={editing?.id ?? 'new'} onSubmit={save}>
          <h3>{editing ? 'Edit category' : 'Add category'}</h3>
          <label>
            Name
            <input name="name" defaultValue={editing?.name} minLength={2} maxLength={100} required />
          </label>
          <label>
            Description <span className="field-hint">Optional</span>
            <textarea name="description" defaultValue={editing?.description ?? ''} maxLength={500} rows={3} />
          </label>
          <div className="vendor-actions">
            <button className="auth-button" type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save category'}</button>
            <button className="text-button" type="button" disabled={saving} onClick={() => setShowForm(false)}>Cancel</button>
          </div>
        </form>
      )}
      {categories.length === 0 ? <p>No categories found.</p> : (
        <AdminTable label="Categories" columns={['Name', 'Description', 'Created', 'Actions']}>
          {categories.map((category) => (
            <tr key={category.id}>
              <td><strong>{category.name}</strong><div className="field-hint">ID #{category.id}</div></td>
              <td>{category.description ?? '—'}</td>
              <td><AdminDate value={category.created_at} /></td>
              <td>
                <div className="vendor-actions">
                  <button
                    type="button" className="text-button" disabled={saving || showForm}
                    onClick={() => openForm(category)} aria-label={`Edit ${category.name}`}
                  >Edit</button>
                  <button
                    type="button" className="text-button" disabled={saving || showForm}
                    onClick={() => remove(category)} aria-label={`Delete ${category.name}`}
                  >Delete</button>
                </div>
              </td>
            </tr>
          ))}
        </AdminTable>
      )}
    </section>
  )
}

export function AdminOrders({ records }) {
  return (
    <section aria-labelledby="admin-orders">
      <h2 id="admin-orders">Orders</h2>
      {records.length === 0 ? <p>No orders placed yet.</p> : (
        <AdminTable label="All orders" columns={['Order', 'Customer', 'Placed', 'Updated', 'Status', 'Total']}>
          {records.map((order) => (
            <tr key={order.id}>
              <td><strong>#{order.id}</strong></td>
              <td>Customer #{order.customer_id}</td>
              <td><AdminDate value={order.created_at} /></td>
              <td><AdminDate value={order.updated_at} /></td>
              <td><span className="order-status">{order.status}</span></td>
              <td>{formatPrice(order.total_amount)}</td>
            </tr>
          ))}
        </AdminTable>
      )}
    </section>
  )
}
