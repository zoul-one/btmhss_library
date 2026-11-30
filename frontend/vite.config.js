import path from 'node:path'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import frappeui from 'frappe-ui/vite'

export default defineConfig({
  plugins: [
    frappeui({
      frontendRoute: '/library',
      buildConfig: {
        outDir: '../btmhss_library/public/frontend',
        baseUrl: '/assets/btmhss_library/frontend/',
        indexHtmlPath: '../btmhss_library/www/library.html',
        sourcemap: false,
      },
    }),
    vue(),
  ],
  resolve: {
    alias: { '@': path.resolve(import.meta.dirname, 'src') },
  },
})
