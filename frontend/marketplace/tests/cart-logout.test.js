import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

test('login keeps the guest cart and logout removes it before the next page loads', async (t) => {
  const cartKey = 'quick-commerce.cart'
  const tokenKey = 'quick-commerce.access-token'
  const savedCart = [{ product: { id: 7, name: 'Milk' }, quantity: '2' }]
  const storage = new Map([[cartKey, JSON.stringify(savedCart)]])
  const originalStorage = Object.getOwnPropertyDescriptor(globalThis, 'sessionStorage')
  Object.defineProperty(globalThis, 'sessionStorage', {
    configurable: true,
    value: {
      getItem: (key) => storage.get(key) ?? null,
      setItem: (key, value) => storage.set(key, value),
      removeItem: (key) => storage.delete(key),
    },
  })
  t.after(() => {
    if (originalStorage) Object.defineProperty(globalThis, 'sessionStorage', originalStorage)
    else delete globalThis.sessionStorage
  })
  t.mock.method(globalThis, 'fetch', async (path) =>
    Response.json(path.endsWith('/login')
      ? { access_token: 'test-token', token_type: 'bearer' }
      : { id: 1, role: 'customer' }),
  )

  const vite = await createServer({
    configLoader: 'native',
    appType: 'custom',
    server: { middlewareMode: true, hmr: false, watch: null },
  })
  t.after(() => vite.close())
  const { AuthProvider, useAuth } = await vite.ssrLoadModule('/src/context/AuthContext.jsx')
  const { CartProvider, useCart } = await vite.ssrLoadModule('/src/context/CartContext.jsx')
  let auth
  let items

  function ReadContexts() {
    auth = useAuth()
    items = useCart().items
    return null
  }

  function loadPage() {
    renderToStaticMarkup(createElement(CartProvider, null,
      createElement(AuthProvider, null, createElement(ReadContexts)),
    ))
  }

  loadPage()
  assert.deepEqual(items, savedCart)
  await auth.login({ email: 'customer@example.com', password: 'example-password' })
  assert.equal(storage.get(tokenKey), 'test-token')
  assert.deepEqual(JSON.parse(storage.get(cartKey)), savedCart)

  auth.logout()
  assert.equal(storage.has(tokenKey), false)
  assert.equal(storage.has(cartKey), false)
  loadPage()
  assert.deepEqual(items, [])
})
