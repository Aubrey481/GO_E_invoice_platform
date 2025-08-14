import { afterEach, vi } from 'vitest'
import { cleanup } from '@testing-library/vue'

// Key: Create a callable global ElMessage mock with success/error/warning/info methods
const elMsgFn = vi.fn()
globalThis.ElMessage = Object.assign(elMsgFn, {
  success: vi.fn(),
  error: vi.fn(),
  warning: vi.fn(),
  info: vi.fn(),
})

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

// Cleanup after each test case
afterEach(() => {
  cleanup()              //  Unmount Vue components
  localStorage.clear()   //  Clear localStorage
  vi.clearAllMocks()     //  Reset all Vitest mocks
})
