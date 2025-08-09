import { vi } from 'vitest'

// 统一的 ElMessage spy
const { elMessageSpy, pushMock } = vi.hoisted(() => {
  const msgSpy = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  const routerPushSpy = vi.fn()
  return { elMessageSpy: msgSpy, pushMock: routerPushSpy }
})

// 保留真实模块，只替换 ElMessage；同时覆盖 element-plus 和 element-plus/es 两个入口
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return { ...actual, ElMessage: elMessageSpy }
})
vi.mock('element-plus/es', async () => {
  const actual = await vi.importActual('element-plus/es')
  return { ...actual, ElMessage: elMessageSpy }
})

// mock vue-router 的 useRouter().push，便于断言跳转
vi.mock('vue-router', () => ({
  useRouter: () => ({ push: pushMock }),
}))

// ── 其余 import（必须放在 mocks 之后）────────────────────────────────────────
import { describe, it, expect, beforeEach, afterEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import ElementPlus from 'element-plus'
import Login from '@/views/Login.vue'

// 工具：挂载与表单填写
const mountFactory = () =>
  mount(Login, {
    global: { plugins: [ElementPlus] },
  })

const fillForm = async (wrapper, email = 'user@test.com', pw = '123456') => {
  await wrapper.find('input[placeholder="Please enter your email"]').setValue(email)
  await wrapper.find('input[placeholder="Please enter your password"]').setValue(pw)
  await wrapper.vm.$nextTick()
}

// 每个用例后清理
afterEach(() => {
  localStorage.clear()
  vi.clearAllMocks()
})

// =============== 单元测试（UI/交互/校验，不走网络） ===============
describe('Login.vue - Unit Test', () => {
  it('renders title, inputs, and buttons', () => {
    const wrapper = mountFactory()
    expect(wrapper.text()).toContain('Welcome to GO E-INVOICE')
    expect(wrapper.text()).toContain('Login')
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
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('password length < 6 click Login, blocked by validation, no fetch', async () => {
    const wrapper = mountFactory()
    const fetchSpy = vi.spyOn(global, 'fetch')
    await wrapper.find('input[placeholder="Please enter your email"]').setValue('a@b.com')
    await wrapper.find('input[placeholder="Please enter your password"]').setValue('12345')
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('click Register button should navigate to /signup', async () => {
    const wrapper = mountFactory()
    await wrapper.get('button.el-button--text').trigger('click')
    expect(pushMock).toHaveBeenCalledWith('/signup')
  })
})

// =============== 集成测试（含网络 + 路由 + 定时器） ===============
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

    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: true,
      json: async () => fakeResponse,
    })

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    // 存储校验
    expect(localStorage.getItem('access_token')).toBe('abc.def.ghi')
    expect(JSON.parse(localStorage.getItem('userInfo') || '{}')).toEqual({
      email: 'user@test.com',
      username: 'tester',
    })
    expect(localStorage.getItem('userId')).toBe('42')

    // 成功提示
    expect(elMessageSpy.success).toHaveBeenCalledWith('Login success!')

    // 1 秒后跳转
    expect(pushMock).not.toHaveBeenCalled()
    vi.advanceTimersByTime(1000)
    await flushPromises()
    expect(pushMock).toHaveBeenCalledWith('/manager/home')
  })

  it('backend error: show server message, no navigation, no token stored', async () => {
    vi.spyOn(global, 'fetch').mockResolvedValueOnce({
      ok: false,
      json: async () => ({ error: { message: 'Bad credentials' } }),
    })

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Bad credentials')
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(pushMock).not.toHaveBeenCalled()
  })

  it('network error: show "Network error", no navigation', async () => {
    vi.spyOn(global, 'fetch').mockRejectedValueOnce(new Error('boom'))

    const wrapper = mountFactory()
    await fillForm(wrapper)
    await wrapper.get('button.el-button--primary').trigger('click')
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Network error')
    expect(pushMock).not.toHaveBeenCalled()
  })
})
