import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'

// Check if it's test environment
const isTest = !!process.env.VITEST

export default defineConfig({
  plugins: [
    vue(), 
    AutoImport({
      resolvers: [ElementPlusResolver()], 
    }),
    Components({
      resolvers: [
        ElementPlusResolver({
          importStyle: isTest ? false : 'sass', 
        }),
      ],
    }),
  ],
  css: {
    preprocessorOptions: {
      scss: {
        // Import global SCSS style 
        additionalData: isTest ? '' : '@use "@/assets/css/index.scss" as *;',
      },
    },
  },
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./src/tests/setup.js'],
    css: true,
    deps: {
      inline: ['element-plus'],
    },
  },
})
