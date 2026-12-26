
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const isDocker = process.env.DEV_HOST === '0.0.0.0'

export default defineConfig({
  plugins: [react()],

  server: {
    // Network
    host: process.env.DEV_HOST || 'localhost',
    port: 5173,
    strictPort: true,

    // Host security
    allowedHosts: [],

    // Browser
    open: false,

    // API integration
    proxy: {
      '/api': {
        target: process.env.API_PROXY_TARGET || 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },

    // Hot Module Replacement
    hmr: {
      overlay: true,
    },

    // File watcher
    watch: {
      ignored: [
        '**/.git/**',
        '**/node_modules/**',
        '**/dist/**',
        '**/coverage/**',
      ],
      ...(isDocker ? { usePolling: true } : {}),
    },

    // Development diagnostics
    forwardConsole: {
      unhandledErrors: true,
      logLevels: ['warn', 'error'],
    },

    // Startup optimization
    warmup: {
      clientFiles: [
        './src/main.tsx',
        './src/App.tsx',
      ],
    },

    // Filesystem security
    fs: {
      strict: true,
    },
  },
})
