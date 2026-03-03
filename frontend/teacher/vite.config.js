import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  base: '/teacher/',
  server: {
    port: 3003,
    proxy: {
      '/user': 'http://localhost:8080',
      '/srms': 'http://localhost:8080',
      '/api': 'http://localhost:8080',
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          'vue-vendor': ['vue', 'vue-router', 'pinia'],
          'element-plus': ['element-plus', '@element-plus/icons-vue'],
          'axios': ['axios'],
        },
      },
    },
    chunkSizeWarningLimit: 600,
  },
})
