import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'

// ===== 1) 使用 vi.hoisted 提前定义给 mock 用到的变量 =====
const { elMessageSpy, routerPushMock } = vi.hoisted(() => {
  const msg = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  const push = vi.fn()
  return { elMessageSpy: msg, routerPushMock: push }
})

// ===== 2) 模块 mock（会被 Vitest 提升，所以只能引用 hoisted 变量）=====
vi.mock('element-plus', async () => {
  try {
    const actual = await vi.importActual('element-plus')
    return { ...actual, ElMessage: elMessageSpy }
  } catch {
    return { ElMessage: elMessageSpy }
  }
})

vi.mock('element-plus/es', async () => {
  try {
    const actual = await vi.importActual('element-plus/es')
    return { ...actual, ElMessage: elMessageSpy }
  } catch {
    return { ElMessage: elMessageSpy }
  }
})

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push: (...args) => routerPushMock(...args),
  }),
}))

// ===== 3) 引入待测组件（在 mocks 之后）=====
import Signup from '@/views/Signup.vue'

// ===== 4) 小工具 =====
function getButtonByText(wrapper, text) {
  const buttons = wrapper.findAll('button')
  const btn = buttons.find(b => b.text().trim() === text)
  if (!btn) throw new Error(`Button with text "${text}" not found`)
  return btn
}

async function fillValidForm(wrapper) {
  await wrapper.get('input[placeholder="Please enter your email"]').setValue('user@example.com')
  await wrapper.get('input[placeholder="Please enter your username"]').setValue('john')
  await wrapper.get('input[placeholder="Please enter your password"]').setValue('123456')
  await wrapper.get('input[placeholder="Please confirm your password"]').setValue('123456')
}

// ===== 5) 单元 + 集成测试 =====
describe('Signup.vue (unit + integration)', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
    // 还原 hoisted 里的 spy 的调用记录
    elMessageSpy.mockClear?.()
    elMessageSpy.success?.mockClear?.()
    elMessageSpy.error?.mockClear?.()
    routerPushMock.mockClear()
  })

  // ---------- 单元测试 ----------
  it('Click "Back to login" should navigate to /login', async () => {
    const wrapper = mount(Signup)
    await getButtonByText(wrapper, 'Back to login').trigger('click')
    expect(routerPushMock).toHaveBeenCalledWith('/login')
  })

  it('Empty form clicking Register: should not send request', async () => {
    const wrapper = mount(Signup)
    const fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({ ok: true })

    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(fetchSpy).not.toHaveBeenCalled()
    expect(elMessageSpy).not.toHaveBeenCalled()
  })

  it('Username longer than 15 characters: should not submit', async () => {
    const wrapper = mount(Signup)
    await wrapper.get('input[placeholder="Please enter your email"]').setValue('a@b.com')
    await wrapper.get('input[placeholder="Please enter your username"]').setValue('x'.repeat(16))
    await wrapper.get('input[placeholder="Please enter your password"]').setValue('123456')
    await wrapper.get('input[placeholder="Please confirm your password"]').setValue('123456')

    const fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({ ok: true })

    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('Password shorter than 6 characters: should not submit', async () => {
    const wrapper = mount(Signup)
    await wrapper.get('input[placeholder="Please enter your email"]').setValue('a@b.com')
    await wrapper.get('input[placeholder="Please enter your username"]').setValue('abc')
    await wrapper.get('input[placeholder="Please enter your password"]').setValue('12345')
    await wrapper.get('input[placeholder="Please confirm your password"]').setValue('12345')

    const fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({ ok: true })

    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('Passwords do not match: should not submit', async () => {
    const wrapper = mount(Signup)
    await wrapper.get('input[placeholder="Please enter your email"]').setValue('a@b.com')
    await wrapper.get('input[placeholder="Please enter your username"]').setValue('abc')
    await wrapper.get('input[placeholder="Please enter your password"]').setValue('123456')
    await wrapper.get('input[placeholder="Please confirm your password"]').setValue('xxxxxx')

    const fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({ ok: true })

    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(fetchSpy).not.toHaveBeenCalled()
  })

  // ---------- 集成测试 ----------
  it('Successful registration: show success message; request body correct; navigate to /login after 2 seconds', async () => {
    vi.useFakeTimers()

    const fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({
      ok: true,
      json: async () => ({ success: true }),
    })

    const wrapper = mount(Signup)

    await fillValidForm(wrapper)
    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(elMessageSpy).toHaveBeenCalled()
    expect(elMessageSpy.mock.calls[0][0]).toMatchObject({
      message: 'Register success!',
      type: 'success',
    })

    const [url, options] = fetchSpy.mock.calls[0]
    expect(url).toBe('http://localhost:5020/signup')
    const body = JSON.parse(options.body)
    expect(body).toEqual({
      email: 'user@example.com',
      username: 'john',
      password: '123456',
      confirm_password: '123456',
    })

    expect(routerPushMock).not.toHaveBeenCalled()
    vi.advanceTimersByTime(2000)
    await flushPromises()
    expect(routerPushMock).toHaveBeenCalledWith('/login')

    vi.useRealTimers()
  })

  it('Failed registration: show error message; should not navigate', async () => {
    vi.useFakeTimers()

    vi.spyOn(global, 'fetch').mockResolvedValue({
      ok: false,
      json: async () => ({ success: false }),
    })

    const wrapper = mount(Signup)

    await fillValidForm(wrapper)
    await getButtonByText(wrapper, 'Register').trigger('click')
    await flushPromises()

    expect(elMessageSpy).toHaveBeenCalled()
    expect(elMessageSpy.mock.calls[0][0]).toMatchObject({
      message: 'Register failed. Please try again.',
      type: 'error',
    })

    vi.advanceTimersByTime(2000)
    await flushPromises()
    expect(routerPushMock).not.toHaveBeenCalled()

    vi.useRealTimers()
  })
})
