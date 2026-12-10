import { apiRequest } from './api.js'

export const maxQuantity = 2_147_483_647

export function parseQuantity(value) {
  if (!/^\d+$/.test(String(value))) return null
  const number = Number(value)
  return number > 0 && number <= maxQuantity ? number : null
}

const currency = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

export function formatPrice(price) {
  return currency.format(Number(price))
}

export function catalogPath(search, categoryId) {
  const filters = new URLSearchParams()
  if (search.trim()) filters.set('search', search.trim())
  if (categoryId) filters.set('category_id', categoryId)
  return filters.size ? `/customer/products/search?${filters}` : '/customer/products'
}

export async function placeOrder(items, accessToken) {
  if (!accessToken) throw new Error('Sign in before checking out.')
  if (!items.length) throw new Error('Your cart is empty.')

  const orderItems = items.map(({ product, quantity }) => {
    const parsed = parseQuantity(quantity)
    if (parsed === null) throw new Error('Enter a valid whole-number quantity for every item.')
    return { product_id: product.id, quantity: parsed }
  })

  return apiRequest('/customer/orders', {
    method: 'POST',
    accessToken,
    body: { items: orderItems },
  })
}
