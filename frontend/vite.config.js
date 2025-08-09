import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import AutoImport from 'unplugin-auto-import/vite'
import Components from 'unplugin-vue-components/vite'
import { ElementPlusResolver } from 'unplugin-vue-components/resolvers'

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
          // 测试里不自动注入样式（避免额外 scss 引入）
          importStyle: isTest ? false : 'sass',
        }),
      ],
    }),
  ],
  css: {
    preprocessorOptions: {
      scss: {
        // 关键：测试时不要把你的全局 index.scss 强插进来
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

    // 关键：让 Vitest 处理 CSS，且把 element-plus 走 Vite 的打包链
    css: true,
    deps: {
      inline: ['element-plus'],
    },
  },
})
