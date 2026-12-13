import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueJsx from '@vitejs/plugin-vue-jsx'
import vueDevTools from 'vite-plugin-vue-devtools'
import UnoCSS from 'unocss/vite'


// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueJsx(),
    vueDevTools(),
    UnoCSS()
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
      '@http': fileURLToPath(new URL('./src/http', import.meta.url)),
    },
  },
  server: {
    port: 8080, // 端口号
    open: true, // 启动自动打开浏览器
    // strictPort: true, // 可选：端口被占用直接报错，不会自动换端口
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000', // 后端fastapi地址
        changeOrigin: true,
      }
    }
  }
})
