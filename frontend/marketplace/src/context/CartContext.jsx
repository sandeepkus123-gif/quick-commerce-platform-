import { createContext, useContext, useEffect, useState } from 'react'
import { maxQuantity, parseQuantity } from '../services/customer.js'

const CartContext = createContext(null)
const storageKey = 'quick-commerce.cart'

export function CartProvider({ children }) {
  const [items, setItems] = useState(() => {
    try {
      const saved = JSON.parse(sessionStorage.getItem(storageKey) ?? '[]')
      return Array.isArray(saved) ? saved.filter((item) => Number.isInteger(item?.product?.id)) : []
    } catch {
      return []
    }
  })

  useEffect(() => {
    if (items.length) sessionStorage.setItem(storageKey, JSON.stringify(items))
    else sessionStorage.removeItem(storageKey)
  }, [items])

  function addProduct(product) {
    setItems((current) => {
      const saved = current.find((item) => item.product.id === product.id)
      if (!saved) return [...current, { product, quantity: '1' }]
      const quantity = Math.min((parseQuantity(saved.quantity) ?? 0) + 1, maxQuantity)
      return current.map((item) => item === saved ? { product, quantity: String(quantity) } : item)
    })
  }

  function setQuantity(id, quantity) {
    setItems((current) => current.map((item) =>
      item.product.id === id ? { ...item, quantity } : item,
    ))
  }

  function removeProduct(id) {
    setItems((current) => current.filter((item) => item.product.id !== id))
  }

  function clearCart() {
    sessionStorage.removeItem(storageKey)
    setItems([])
  }

  return (
    <CartContext.Provider value={{ items, addProduct, setQuantity, removeProduct, clearCart }}>
      {children}
    </CartContext.Provider>
  )
}

export function useCart() {
  return useContext(CartContext)
}
