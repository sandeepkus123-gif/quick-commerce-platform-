import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  deleteAdminCategory,
  saveAdminCategory,
  updateProductVisibility,
  updateVendorApproval,
} from '../src/services/admin.js'

test('vendor approval sends the backend status query and uses the returned vendor', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ id: 8, status: 'approved' }))

  assert.equal((await updateVendorApproval(8, 'approved', 'admin-token')).status, 'approved')
  await updateVendorApproval(8, 'rejected', 'admin-token')

  assert.deepEqual(fetch.mock.calls.map(({ arguments: [path, options] }) => [path, options.method]), [
    ['/api/v1/admin/vendors/8/status?vendor_status=approved', 'PATCH'],
    ['/api/v1/admin/vendors/8/status?vendor_status=rejected', 'PATCH'],
  ])
  const options = fetch.mock.calls[0].arguments[1]
  assert.equal(options.headers.Authorization, 'Bearer admin-token')
  assert.equal(options.body, undefined)
  assert.throws(() => updateVendorApproval(8, 'pending', 'admin-token'), /Approve or Reject/)
})

test('admin product visibility supports both boolean values as query parameters', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async (path) =>
    Response.json({ id: 2, is_active: path.endsWith('true') }),
  )

  assert.equal((await updateProductVisibility(2, false, 'admin-token')).is_active, false)
  assert.equal((await updateProductVisibility(2, true, 'admin-token')).is_active, true)
  assert.deepEqual(fetch.mock.calls.map(({ arguments: [path, options] }) => [path, options.method, options.body]), [
    ['/api/v1/admin/products/2/status?is_active=false', 'PATCH', undefined],
    ['/api/v1/admin/products/2/status?is_active=true', 'PATCH', undefined],
  ])
})

test('category creation and editing use the existing admin paths and CategoryCreate fields', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ id: 3 }))

  await saveAdminCategory({ name: ' Pantry ', description: '', id: 12 }, 'admin-token')
  await saveAdminCategory({ name: ' Grains ', description: ' Rice and oats ' }, 'admin-token', 3)

  assert.deepEqual(fetch.mock.calls.map(({ arguments: [path, options] }) => [path, options.method, JSON.parse(options.body)]), [
    ['/api/v1/admin/categories', 'POST', { name: 'Pantry', description: null }],
    ['/api/v1/admin/categories/3', 'PUT', { name: 'Grains', description: 'Rice and oats' }],
  ])
})

test('invalid categories are rejected before sending a request', (t) => {
  const fetch = t.mock.method(globalThis, 'fetch')
  assert.throws(() => saveAdminCategory({ name: ' X ', description: '' }, 'admin-token'), /2 and 100/)
  assert.throws(() => saveAdminCategory({ name: 'Grains', description: 'a'.repeat(501) }, 'admin-token'), /500 characters/)
  assert.equal(fetch.mock.callCount(), 0)
})

test('category deletion sends DELETE and surfaces the backend conflict', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ detail: 'Category cannot be deleted while it is referenced by products' }, { status: 409 }),
  )
  fetch.mock.mockImplementationOnce(async () => Response.json({ message: 'Category deleted successfully' }))

  assert.equal((await deleteAdminCategory(3, 'admin-token')).message, 'Category deleted successfully')
  assert.equal(fetch.mock.calls[0].arguments[0], '/api/v1/admin/categories/3')
  assert.equal(fetch.mock.calls[0].arguments[1].method, 'DELETE')
  await assert.rejects(deleteAdminCategory(4, 'admin-token'), {
    message: 'Category cannot be deleted while it is referenced by products',
    status: 409,
  })
})
