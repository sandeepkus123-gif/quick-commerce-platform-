import { apiRequest } from './api.js'
import { maxQuantity } from './customer.js'

export const orderStatuses = ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']

export function registerVendor({ store_name, description }, accessToken) {
  return apiRequest('/vendors/register', {
    method: 'POST',
    body: { store_name: store_name.trim(), description: description.trim() || null },
    accessToken,
  })
}

export function saveVendorProduct(fields, accessToken, productId) {
  const price = fields.price.trim()
  const categoryId = Number(fields.category_id)
  if (!Number.isInteger(categoryId) || categoryId < 1 || categoryId > maxQuantity) {
    throw new Error('Enter a valid category ID.')
  }
  if (!/^\d{1,8}(\.\d{1,2})?$/.test(price) || Number(price) <= 0) {
    throw new Error('Enter a positive price with up to eight digits before the decimal and two after it.')
  }
  return apiRequest(productId == null ? '/products' : `/products/${productId}`, {
    method: productId == null ? 'POST' : 'PUT',
    body: {
      category_id: categoryId,
      name: fields.name.trim(),
      brand: fields.brand.trim() || null,
      description: fields.description.trim() || null,
      unit: fields.unit.trim(),
      image_url: fields.image_url.trim() || null,
      price,
    },
    accessToken,
  })
}

export function deleteVendorProduct(productId, accessToken) {
  return apiRequest(`/products/${productId}`, { method: 'DELETE', accessToken })
}

export function saveVendorStock(productId, quantity, accessToken) {
  if (!/^\d+$/.test(String(quantity)) || Number(quantity) > maxQuantity) {
    throw new Error('Enter a whole-number stock quantity of zero or more.')
  }
  return apiRequest(`/inventory/${productId}`, {
    method: 'PUT',
    body: { quantity: Number(quantity) },
    accessToken,
  })
}

export function changeVendorOrderStatus(orderId, status, accessToken) {
  if (!orderStatuses.includes(status)) throw new Error('Select a valid order status.')
  const query = new URLSearchParams({ new_status: status })
  return apiRequest(`/vendors/orders/${orderId}/status?${query}`, { method: 'PATCH', accessToken })
}
