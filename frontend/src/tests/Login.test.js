import { vi } from 'vitest'

// Unified ElMessage mock
const { elMessageSpy, pushMock } = vi.hoisted(() => {
  // Create a message spy with success/error/warning/info methods
  const msgSpy = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  // Create router push spy
  const routerPushSpy = vi.fn()
  return { elMessageSpy: msgSpy, pushMock: routerPushSpy }
})

// Keep real module, replace only ElMessage (covering element-plus and element-plus/es)
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return { ...actual, ElMessage: elMessageSpy }
})
vi.mock('element-plus/es', async () => {
  const actual = await vi.importActual('element-plus/es')
  return { ...actual, ElMessage: elMessageSpy }
})


//  for navigation assertions
vi.mock('vue-router', () => ({
  useRouter: () => ({ push: pushMock }),
}))

import { describe, it, expect, beforeEach, afterEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import ElementPlus from 'element-plus'
import Login from '@/views/Login.vue'

const mountFactory = () =>
  mount(Login, {
    global: { plugins: [ElementPlus] },
  })

// Helper: fill form inputs
const fillForm = async (wrapper, email = 'user@test.com', pw = '123456') => {
  await wrapper.find('input[placeholder="Please enter your email"]').setValue(email)
  await wrapper.find('input[placeholder="Please enter your password"]').setValue(pw)
  await wrapper.vm.$nextTick()
}

// Clear localStorage and mocks after each test
afterEach(() => {
  localStorage.clear()
  vi.clearAllMocks()
})

// Unit tests (UI/interactions/validation, no network)
describe('Login.vue - Unit Test', () => {
  it('renders title, inputs, and buttons', () => {
    const wrapper = mountFactory()
    expect(wrapper.text()).toContain('Welcome to GO E-INVOICE')
    expect(wrapper.text()).toContain('Login')
    // Check if inputs and buttons exist
    expect(wrapper.find('input[placeholder="Please enter your email"]').exists()).toBe(true)
    expect(wrapper.find('input[placeholder="Please enter your password"]').exists()).toBe(true)
    expect(wrapper.find('button.el-button--text').exists()).toBe(true)     // Register
    expect(wrapper.find('button.el-button--primary').exists()).toBe(true)  // Login
  })

  it('empty form click Login, blocked by validation, no fetch', async () => {
    const wrapper = mountFactory()
    const fetchSpy = vi.spyOn(global, 'fetch')
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()
    // No fetch request if form is empty
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('password length < 6 click Login, blocked by validation, no fetch', async () => {
    const wrapper = mountFactory()
    const fetchSpy = vi.spyOn(global, 'fetch')
    await wrapper.find('input[placeholder="Please enter your email"]').setValue('a@b.com')
    await wrapper.find('input[placeholder="Please enter your password"]').setValue('12345')
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()
    // No fetch if password length < 6
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('click Register button should navigate to /signup', async () => {
    const wrapper = mountFactory()
    await wrapper.get('button.el-button--text').trigger('click')
    // Clicking register should navigate to /signup
    expect(pushMock).toHaveBeenCalledWith('/signup')
  })
})

// Integration tests (with network + router + timers)
describe('Login.vue - Integration Test', () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it('login success: store local data, show success, navigate after 1s', async () => {
    const fakeResponse = {
      access_token: 'abc.def.ghi',
      email: 'user@test.com',
      username: 'tester',
      user_id: 42,
    }

    // Mock backend success response
    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: true,
      json: async () => fakeResponse,
    })

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    // Check local storage
    expect(localStorage.getItem('access_token')).toBe('abc.def.ghi')
    expect(JSON.parse(localStorage.getItem('userInfo') || '{}')).toEqual({
      email: 'user@test.com',
      username: 'tester',
    })
    expect(localStorage.getItem('userId')).toBe('42')

    // Success message
    expect(elMessageSpy.success).toHaveBeenCalledWith('Login success!')

    // Navigate after 1 second
    expect(pushMock).not.toHaveBeenCalled()
    vi.advanceTimersByTime(1000)
    await flushPromises()
    expect(pushMock).toHaveBeenCalledWith('/manager/home')
  })

  it('backend error: show server message, no navigation, no token stored', async () => {
    // Mock backend error response
    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: false,
      json: async () => ({ error: { message: 'Bad credentials' } }),
    })

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    // Show error message, no navigation, no token stored
    expect(elMessageSpy.error).toHaveBeenCalledWith('Bad credentials')
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(pushMock).not.toHaveBeenCalled()
  })

  it('network error: show "Network error", no navigation', async () => {
    // Mock network error
    vi.spyOn(global, 'fetch').mockRejectedValueOnce(new Error('boom'))

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    // Show network error message, no navigation
    expect(elMessageSpy.error).toHaveBeenCalledWith('Network error')
    expect(pushMock).not.toHaveBeenCalled()
  })
})
