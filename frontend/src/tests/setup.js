import { afterEach, vi } from 'vitest'
import { cleanup } from '@testing-library/vue'

// 关键：做成一个可调用的函数，并挂载 success/error 等方法
const elMsgFn = vi.fn()
globalThis.ElMessage = Object.assign(elMsgFn, {
  success: vi.fn(),
  error: vi.fn(),
  warning: vi.fn(),
  info: vi.fn(),
})

// 可选：matchMedia 兼容
if (!window.matchMedia) {
  window.matchMedia = () => ({
    matches: false,
    media: '',
    onchange: null,
    addListener: () => {},
    removeListener: () => {},
    addEventListener: () => {},
    removeEventListener: () => {},
    dispatchEvent: () => false,
  })
}

afterEach(() => {
  cleanup()
  localStorage.clear()
  vi.clearAllMocks()
})
