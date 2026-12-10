import { useState } from 'react'
import ProductImage from '../components/ProductImage.jsx'
import { useAuth } from '../context/AuthContext.jsx'
import { catalogPath, formatPrice } from '../services/customer.js'
import useApiData from '../services/useApiData.js'

export default function CatalogPage() {
  const { user, accessToken, isRestoring } = useAuth()
  const filters = new URLSearchParams(window.location.search)
  const search = filters.get('search') ?? ''
  const categoryId = filters.get('category_id') ?? ''
  const [selectedCategory, setSelectedCategory] = useState(categoryId)
  const categories = useApiData(user?.role === 'customer' ? '/customer/categories' : null, accessToken)
  const products = useApiData(catalogPath(search, categoryId))

  return (
    <section aria-labelledby="catalog-title">
      <h1 id="catalog-title" className="shop-title">Shop groceries</h1>
      <form className="auth-form catalog-filters" action="/catalog/" method="get">
        <label>
          Search products
          <input type="search" name="search" defaultValue={search} placeholder="Product name" />
        </label>
        <label>
          Category
          <select
            name="category_id"
            value={selectedCategory}
            onChange={(event) => setSelectedCategory(event.target.value)}
            disabled={!categories.data}
          >
            <option value="">All categories</option>
            {selectedCategory && !categories.data?.some((category) => String(category.id) === selectedCategory) && (
              <option value={selectedCategory}>Selected category</option>
            )}
            {categories.data?.map((category) => (
              <option key={category.id} value={category.id}>{category.name}</option>
            ))}
          </select>
        </label>
        <button className="auth-button" type="submit">Search</button>
        {(search || categoryId) && <a href="/catalog/">Clear filters</a>}
      </form>
      {!user && !isRestoring && <p><a href="/login/">Sign in as a customer</a> to select a category.</p>}
      {categories.loading && <p role="status">Loading categories…</p>}
      {categories.error && <p className="auth-error" role="alert">{categories.error}</p>}
      {products.loading && <p role="status">Loading products…</p>}
      {products.error && <p className="auth-error" role="alert">{products.error}</p>}
      {products.data?.length === 0 && <p>No products found.</p>}
      {products.data?.length > 0 && (
        <div className="product-grid">
          {products.data.map((product) => (
            <article className="product-card" key={product.id}>
              <a href={`/product/?id=${product.id}`} className="product-card-link">
                <ProductImage product={product} />
                <div className="product-card-body">
                  <h2>{product.name}</h2>
                  <p>{product.description || 'No description available.'}</p>
                  <div className="product-meta">
                    <span>{product.unit}</span>
                    <strong>{formatPrice(product.price)}</strong>
                  </div>
                </div>
              </a>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}
