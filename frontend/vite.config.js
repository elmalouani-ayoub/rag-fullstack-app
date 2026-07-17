import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// En dev, on proxifie les appels API vers le backend FastAPI (port 8000),
// ce qui evite les soucis de CORS et reproduit le comportement de prod (nginx).
export default defineConfig({
  plugins: [vue()],
  base: './',
  server: {
    port: 5173,
    proxy: {
      '/ask': 'http://localhost:8000',
      '/health': 'http://localhost:8000',
    },
  },
})
