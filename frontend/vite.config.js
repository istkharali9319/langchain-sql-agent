import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The dev server forwards every /api/* request to FastAPI on port 8020,
// so the React code can call '/api/v1/...' without CORS issues.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5191,
    strictPort: true,
    proxy: {
      '/api': 'http://localhost:8020',
    },
  },
})
