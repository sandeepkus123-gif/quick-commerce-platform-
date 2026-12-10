const fieldLabels = {
  full_name: 'Full name',
  email: 'Email',
  password: 'Password',
  store_name: 'Store name',
  description: 'Description',
  category_id: 'Category ID',
  name: 'Product name',
  brand: 'Brand',
  unit: 'Pack size',
  image_url: 'Image URL',
  price: 'Price',
  quantity: 'Quantity',
  new_status: 'Order status',
}

function errorMessage(detail, status) {
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map(({ loc, msg }) => {
      const label = fieldLabels[loc?.at(-1)]
      return label ? `${label}: ${msg}` : msg
    }).join(' ')
  }
  if (status >= 500) return 'The server could not complete your request. Please try again.'
  return `The request failed (HTTP ${status}).`
}

export async function apiRequest(path, { method = 'GET', body, accessToken, signal } = {}) {
  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (accessToken) headers.Authorization = `Bearer ${accessToken}`

  let response
  try {
    response = await fetch(`/api/v1${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal,
    })
  } catch (error) {
    if (error.name === 'AbortError') throw error
    throw new Error('Could not reach the server. Check your connection and try again.')
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const error = new Error(errorMessage(data?.detail, response.status))
    error.status = response.status
    throw error
  }
  if (data === null) throw new Error('The server returned an unexpected response.')
  return data
}
