import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // while developing, send API requests to the Python server (python -m vodreview serve)
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
})
