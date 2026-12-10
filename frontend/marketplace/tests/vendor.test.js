import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  changeVendorOrderStatus,
  deleteVendorProduct,
  registerVendor,
  saveVendorProduct,
  saveVendorStock,
} from '../src/services/vendor.js'

test('vendor application sends only the backend fields and preserves pending status', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ status: 'pending' }, { status: 201 }))
  const application = await registerVendor({ store_name: ' Fresh Mart ', description: '' }, 'customer-token')
  const [path, options] = fetch.mock.calls[0].arguments
  assert.equal(path, '/api/v1/vendors/register')
  assert.equal(options.method, 'POST')
  assert.equal(options.headers.Authorization, 'Bearer customer-token')
  assert.deepEqual(JSON.parse(options.body), { store_name: 'Fresh Mart', description: null })
  assert.equal(application.status, 'pending')
})

test('product create and update use ProductCreate fields and send price as a decimal string', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ id: 5, price: '29.50' }))
  const fields = {
    category_id: '3', name: ' Salt ', brand: '', description: '', unit: '1 kg',
    image_url: '/comparison-assets/salt.png', price: '29.50', vendor_id: 999,
  }
  await saveVendorProduct(fields, 'vendor-token')
  await saveVendorProduct(fields, 'vendor-token', 5)

  assert.deepEqual(fetch.mock.calls.map(({ arguments: [path, options] }) => [path, options.method]), [
    ['/api/v1/products', 'POST'], ['/api/v1/products/5', 'PUT'],
  ])
  assert.deepEqual(JSON.parse(fetch.mock.calls[1].arguments[1].body), {
    category_id: 3, name: 'Salt', brand: null, description: null, unit: '1 kg',
    image_url: '/comparison-assets/salt.png', price: '29.50',
  })
})

test('invalid category, price, and stock values do not issue requests', (t) => {
  const fetch = t.mock.method(globalThis, 'fetch')
  assert.throws(() => saveVendorProduct({ category_id: '0', price: '20' }, 'token'), /valid category/)
  assert.throws(() => saveVendorProduct({ category_id: '1', price: '20.005' }, 'token'), /positive price/)
  assert.throws(() => saveVendorStock(5, '-1', 'token'), /whole-number/)
  assert.throws(() => saveVendorStock(5, '2.5', 'token'), /whole-number/)
  assert.equal(fetch.mock.callCount(), 0)
})

test('stock update accepts zero and consumes returned quantity without a read request', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ product_id: 5, quantity: 0 }))
  assert.equal((await saveVendorStock(5, '0', 'token')).quantity, 0)
  const [path, options] = fetch.mock.calls[0].arguments
  assert.equal(path, '/api/v1/inventory/5')
  assert.equal(options.method, 'PUT')
  assert.deepEqual(JSON.parse(options.body), { quantity: 0 })
  assert.equal(fetch.mock.callCount(), 1)
})

test('order update sends new_status in the query and accepts the returned status', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({ id: 4, status: 'shipped' }))
  assert.equal((await changeVendorOrderStatus(4, 'shipped', 'token')).status, 'shipped')
  const [path, options] = fetch.mock.calls[0].arguments
  assert.equal(path, '/api/v1/vendors/orders/4/status?new_status=shipped')
  assert.equal(options.method, 'PATCH')
  assert.equal(options.body, undefined)
  assert.throws(() => changeVendorOrderStatus(4, 'unknown', 'token'), /valid order status/)
})

test('delete handles 204 and preserves backend conflict and approval errors', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => new Response(null, { status: 204 }))
  assert.equal(await deleteVendorProduct(5, 'token'), null)
  assert.equal(fetch.mock.calls[0].arguments[0], '/api/v1/products/5')
  assert.equal(fetch.mock.calls[0].arguments[1].method, 'DELETE')

  fetch.mock.mockImplementationOnce(async () => Response.json({ detail: 'Product cannot be deleted' }, { status: 409 }))
  await assert.rejects(deleteVendorProduct(5, 'token'), { message: 'Product cannot be deleted', status: 409 })
  fetch.mock.mockImplementationOnce(async () => Response.json({ detail: 'Vendor account is not approved' }, { status: 403 }))
  await assert.rejects(saveVendorStock(5, '2', 'token'), { message: 'Vendor account is not approved', status: 403 })
})
