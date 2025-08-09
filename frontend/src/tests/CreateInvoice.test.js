import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import CreateInvoice from '@/views/CreateInvoice.vue'

// ===== hoisted spies（Vitest 对模块 mock 要求提前定义）=====
const { elMessageSpy, routerPushSpy } = vi.hoisted(() => {
  const msg = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  const push = vi.fn()
  return { elMessageSpy: msg, routerPushSpy: push }
})

// ===== mock Element Plus（保留真实模块，覆盖消息）=====
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return { ...actual, ElMessage: elMessageSpy }
})
vi.mock('element-plus/es', async () => {
  const actual = await vi.importActual('element-plus/es')
  return { ...actual, ElMessage: elMessageSpy }
})

// ===== mock vue-router（只替换 useRouter）=====
vi.mock('vue-router', async () => {
  const actual = await vi.importActual('vue-router')
  return {
    ...actual,
    useRouter: () => ({ push: routerPushSpy }),
  }
})

describe('CreateInvoice.vue — Unit + Integration Tests', () => {
  let fetchSpy

  const mountComponent = () =>
    mount(CreateInvoice, {
      attachTo: document.body, // 让交互更接近真实环境
    })

  beforeEach(() => {
    vi.useFakeTimers()
    elMessageSpy.mockClear()
    elMessageSpy.success.mockClear()
    elMessageSpy.error.mockClear()
    routerPushSpy.mockClear()
    localStorage.setItem('access_token', 'ACCESS_TOKEN')
    // 默认：任意 fetch 返回 {ok:true, success:true}
    fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })
  })

  afterEach(() => {
    fetchSpy.mockRestore()
    localStorage.clear()
    vi.useRealTimers()
  })

  // ---------- 单元测试：渲染基础 UI ----------
  it('renders title and action buttons', async () => {
    const wrapper = mountComponent()
    await flushPromises()
    expect(wrapper.text()).toContain('Create Your Invoice Here')
    const buttons = wrapper.findAll('button, .el-button')
    expect(buttons.length).toBeGreaterThanOrEqual(3)
  })

  // ---------- 单元测试：通过监听器计算总价 ----------
  it('updates totals when quantity/unitPrice/gst change', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.form.quantity = '2'
    s.form.unitPrice = '10'
    await flushPromises()
    expect(s.form.totalPerItem).toBe('20.00')
    expect(s.form.totalPrice).toBe('20.00')

    s.form.gst = '10'
    await flushPromises()
    expect(s.form.totalPayable).toBe('22.00') // 20 * (1 + 0.1)
  })

  // ---------- 单元测试：handleSubmit 验证阻止必填为空 ----------
  it('handleSubmit shows required error and blocks when required fields are empty', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    await s.handleSubmit()
    await flushPromises()

    // 第一个必填是 supplierGivenName，会提示 “cannot be empty”
    expect(elMessageSpy.error).toHaveBeenCalled()
    expect(elMessageSpy.error.mock.calls[0][0]).toEqual(expect.stringContaining('cannot be empty'))
    // 没有命中后端校验/生成
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  // ---------- 单元测试：handleReset ----------
  it('handleReset clears form, flags and shows success message', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.form.supplierGivenName = 'A'
    s.invoiceNumberDuplicate = true
    s.showValidation = true

    s.handleReset()
    await flushPromises()

    expect(s.form.supplierGivenName).toBe('')
    expect(s.invoiceNumberDuplicate).toBe(false)
    expect(s.showValidation).toBe(false)
    expect(elMessageSpy.success).toHaveBeenCalledWith('Form has been reset.')
  })

  // ---------- 单元测试：handleBack ----------
  it('handleBack pushes to /manager/home', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.handleBack()
    expect(routerPushSpy).toHaveBeenCalledWith('/manager/home')
  })

  // 工具：填充所有必填字段（含 issueDate/description/quantity/unitPrice/gst）
  const fillAllRequired = (s) => {
    s.form.invoiceNote = 'Note'
    s.form.invoiceNumber = 'INV-001'
    s.form.terms = 'Net 7'
    s.form.supplierGivenName = 'Alice'
    s.form.supplierSurname = 'W'
    s.form.supplierEmail = 'a@x.com'
    s.form.customerGivenName = 'Bob'
    s.form.customerSurname = 'Y'
    s.form.customerEmail = 'b@x.com'
    s.form.issueDate = '2025-01-02'
    s.form.description = 'Item'
    s.form.quantity = '3'
    s.form.unitPrice = '12.5'
    s.form.gst = '10'
  }

  // ---------- 集成测试：验证成功 -> 生成成功 ----------
  it('handleSubmit: validate ok, then generate ok => success message and route to /manager/my', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    // 第一次：/invoice/validate => valid: true
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ valid: true }),
    })
    // 第二次：/invoice/generate => success
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(fetchSpy).toHaveBeenNthCalledWith(
      1,
      'http://localhost:5020/invoice/validate',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({ 'Content-Type': 'application/json' }),
        credentials: 'include',
      })
    )
    expect(fetchSpy).toHaveBeenNthCalledWith(
      2,
      'http://localhost:5020/invoice/generate',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          'Content-Type': 'application/json',
          'Authorization': 'Bearer ACCESS_TOKEN',
        }),
      })
    )
    expect(elMessageSpy.success).toHaveBeenCalledWith('Invoice created successfully!')
    expect(routerPushSpy).toHaveBeenCalledWith('/manager/my')
  })

  // ---------- 集成测试：验证失败且发票号重复 ----------
  it('handleSubmit: validate invalid with duplicate invoice number => shows duplicate error, clears number, sets duplicate flag', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)
    s.form.invoiceNumber = 'DUP-001'

    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        valid: false,
        errors: ['Duplicate invoice number'], // 命中重复逻辑
      }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(
      'This invoice number already exists. Please use a different invoice number.'
    )
    expect(s.form.invoiceNumber).toBe('')
    expect(s.invoiceNumberDuplicate).toBe(true)
    // 不会调用 generate
    expect(fetchSpy).toHaveBeenCalledTimes(1)
  })

  // ---------- 集成测试：验证失败但其他后端错误 ----------
  it('handleSubmit: validate invalid with other backend error => shows first error and stops', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        valid: false,
        errors: ['Field X is wrong'],
      }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Field X is wrong')
    expect(fetchSpy).toHaveBeenCalledTimes(1)
  })

  // ---------- 集成测试：生成返回 401（token 过期） ----------
  it('handleSubmit: generate returns 401 => shows login expired and redirects to /login', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ valid: true }),
    })
    fetchSpy.mockResolvedValueOnce({
      ok: false,
      status: 401,
      json: async () => ({ error: 'token expired' }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Login expired. Please login again.')
    expect(routerPushSpy).toHaveBeenCalledWith('/login')
  })

  // ---------- 集成测试：生成返回重复错误 ----------
  it('handleSubmit: generate returns duplicate error => shows duplicate message and marks field', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)
    s.form.invoiceNumber = 'DUP-002'

    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ valid: true }),
    })
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        success: false,
        message: 'Duplicate invoice number',
      }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(
      'This invoice number already exists. Please use a different invoice number.'
    )
    expect(s.form.invoiceNumber).toBe('')
    expect(s.invoiceNumberDuplicate).toBe(true)
  })

  // ---------- 集成测试：生成返回其他错误 ----------
  it('handleSubmit: generate returns other error => shows backend error message', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ valid: true }),
    })
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({
        success: false,
        message: 'Server busy',
      }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Server busy')
    expect(routerPushSpy).not.toHaveBeenCalled()
  })

  // ---------- 集成测试：fetch 网络错误 ----------
  it('handleSubmit: network error => shows network error message', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    fetchSpy.mockRejectedValueOnce(new Error('boom'))

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(expect.stringContaining('Network error: '))
  })
})
