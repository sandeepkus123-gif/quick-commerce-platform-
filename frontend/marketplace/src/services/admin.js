import { apiRequest } from './api.js'

export function updateVendorApproval(vendorId, status, accessToken) {
  if (status !== 'approved' && status !== 'rejected') {
    throw new Error('Select Approve or Reject.')
  }
  const query = new URLSearchParams({ vendor_status: status })
  return apiRequest(`/admin/vendors/${vendorId}/status?${query}`, {
    method: 'PATCH',
    accessToken,
  })
}

export function updateProductVisibility(productId, isActive, accessToken) {
  const query = new URLSearchParams({ is_active: String(isActive) })
  return apiRequest(`/admin/products/${productId}/status?${query}`, {
    method: 'PATCH',
    accessToken,
  })
}

export function saveAdminCategory({ name, description }, accessToken, categoryId) {
  const cleanName = name.trim()
  const cleanDescription = description.trim()
  if (cleanName.length < 2 || cleanName.length > 100) {
    throw new Error('Enter a category name between 2 and 100 characters.')
  }
  if (cleanDescription.length > 500) {
    throw new Error('The description must be 500 characters or fewer.')
  }

  return apiRequest(categoryId == null ? '/admin/categories' : `/admin/categories/${categoryId}`, {
    method: categoryId == null ? 'POST' : 'PUT',
    body: { name: cleanName, description: cleanDescription || null },
    accessToken,
  })
}

export function deleteAdminCategory(categoryId, accessToken) {
  return apiRequest(`/admin/categories/${categoryId}`, { method: 'DELETE', accessToken })
}
