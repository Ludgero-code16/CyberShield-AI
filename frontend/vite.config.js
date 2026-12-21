import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Configure the React development server.
export default defineConfig({

  plugins: [react()],

  server: {

    port: 5173,

    proxy: {

      // Forward API requests to our Python backend.
      '/api': 'http://127.0.0.1:8000'

    }

  }

})
