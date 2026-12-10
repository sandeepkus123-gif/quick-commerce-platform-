import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import { AuthProvider } from './context/AuthContext.jsx'
import { CartProvider } from './context/CartContext.jsx'
import './styles.css'

const root = document.getElementById('root')

createRoot(root).render(
  <StrictMode>
    <CartProvider>
      <AuthProvider>
        <App page={root.dataset.page} />
      </AuthProvider>
    </CartProvider>
  </StrictMode>,
)
