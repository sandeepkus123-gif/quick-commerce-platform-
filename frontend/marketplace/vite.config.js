import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const backend = 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [react()],
  build: {
    rolldownOptions: {
      input: [
        'index.html',
        'login/index.html',
        'register/index.html',
        'account/index.html',
        'catalog/index.html',
        'product/index.html',
        'cart/index.html',
        'orders/index.html',
        'vendor/index.html',
        'vendor/register/index.html',
        'admin/index.html',
      ].map((path) => fileURLToPath(new URL(path, import.meta.url))),
    },
  },
  server: {
    proxy: {
      '/api/v1': backend,
      '/comparison-assets': backend,
    },
  },
})
