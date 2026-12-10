import assert from 'node:assert/strict'
import { test } from 'node:test'
import { catalogPath, parseQuantity, placeOrder } from '../src/services/customer.js'

test('catalog search preserves FastAPI parameter names and encodes input', () => {
  assert.equal(catalogPath('', ''), '/customer/products')
  assert.equal(catalogPath('  milk & oats  ', '3'), '/customer/products/search?search=milk+%26+oats&category_id=3')
  assert.equal(catalogPath('', '3'), '/customer/products/search?category_id=3')
})

test('checkout validates positive whole quantities within the stock column range', () => {
  for (const invalid of ['', '0', '-1', '1.2', '1e2', '2147483648']) {
    assert.equal(parseQuantity(invalid), null)
  }
  assert.equal(parseQuantity('2'), 2)
  assert.equal(parseQuantity('2147483647'), 2147483647)
})

test('checkout submits only product IDs and quantities and reads the server total', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ id: 42, total_amount: '74.00', status: 'pending' }),
  )

  const order = await placeOrder([{ product: { id: 7, price: '34.00' }, quantity: '2' }], 'test-token')

  const [url, options] = fetch.mock.calls[0].arguments
  assert.equal(url, '/api/v1/customer/orders')
  assert.equal(options.method, 'POST')
  assert.equal(options.headers.Authorization, 'Bearer test-token')
  assert.deepEqual(JSON.parse(options.body), { items: [{ product_id: 7, quantity: 2 }] })
  assert.equal(order.total_amount, '74.00')
})

test('invalid quantities never send a checkout request', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => Response.json({}))
  await assert.rejects(placeOrder([{ product: { id: 7 }, quantity: '0' }], 'test-token'), /valid whole-number/)
  assert.equal(fetch.mock.callCount(), 0)
})

test('checkout reports the backend stock error', async (t) => {
  t.mock.method(globalThis, 'fetch', async () =>
    Response.json({ detail: 'Insufficient stock for product Milk' }, { status: 400 }),
  )

  await assert.rejects(
    placeOrder([{ product: { id: 7 }, quantity: '2' }], 'test-token'),
    /Insufficient stock for product Milk/,
  )
})
