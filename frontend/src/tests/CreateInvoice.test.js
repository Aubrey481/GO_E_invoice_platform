import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import CreateInvoice from '@/views/CreateInvoice.vue'

/* - Pre-create spies for ElMessage and router.push */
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

/* Keep real module, override ElMessage only*/
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return { ...actual, ElMessage: elMessageSpy }
})
vi.mock('element-plus/es', async () => {
  const actual = await vi.importActual('element-plus/es')
  return { ...actual, ElMessage: elMessageSpy }
})


vi.mock('vue-router', async () => {
  const actual = await vi.importActual('vue-router')
  return {
    ...actual,
    useRouter: () => ({ push: routerPushSpy }),
  }
})

describe('CreateInvoice.vue — Unit + Integration Tests', () => {
  let fetchSpy

  /* Helper mount */
  const mountComponent = () =>
    mount(CreateInvoice, {
      attachTo: document.body, // Closer to real DOM
    })

  beforeEach(() => {
    vi.useFakeTimers()
    elMessageSpy.mockClear()
    elMessageSpy.success.mockClear()
    elMessageSpy.error.mockClear()
    routerPushSpy.mockClear()
    localStorage.setItem('access_token', 'ACCESS_TOKEN')
    // Default: any fetch resolves ok
    fetchSpy = vi.spyOn(global, 'fetch').mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })
  })


  afterEach(() => {
    // Restore fetch, clear storage, restore timers
    fetchSpy.mockRestore()
    localStorage.clear()
    vi.useRealTimers()
  })

  // ---------- Unit: render basics ----------
  it('renders title and action buttons', async () => {
    const wrapper = mountComponent()
    await flushPromises()
    expect(wrapper.text()).toContain('Create Your Invoice Here')
    const buttons = wrapper.findAll('button, .el-button')
    expect(buttons.length).toBeGreaterThanOrEqual(3)
  })

  // ----------  Unit: watchers compute totals ----------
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

  // ----------  Unit: required fields block submit ----------
  it('handleSubmit shows required error and blocks when required fields are empty', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    await s.handleSubmit()
    await flushPromises()

    //  First required field error
    expect(elMessageSpy.error).toHaveBeenCalled()
    expect(elMessageSpy.error.mock.calls[0][0]).toEqual(expect.stringContaining('cannot be empty'))
    //  No backend calls
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  // ----------  Unit: handleReset ----------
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

  // ----------  Unit: handleBack ----------
  it('handleBack pushes to /manager/home', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState

    s.handleBack()
    expect(routerPushSpy).toHaveBeenCalledWith('/manager/home')
  })

  /*  Helper: fill all required fields */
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

  // ----------  Integration: validate ok ; generate ok ----------
  it('handleSubmit: validate ok, then generate ok => success message and route to /manager/my', async () => {
    const wrapper = mountComponent()
    const s = wrapper.vm.$.setupState
    fillAllRequired(s)

    // 1)  /invoice/validate => valid: true
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ valid: true }),
    })
    // 2) /invoice/generate => success
    fetchSpy.mockResolvedValueOnce({
      ok: true,
      status: 200,
      json: async () => ({ success: true }),
    })

    await s.handleSubmit()
    await flushPromises()

    //  Assert request payloads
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

  // ----------Integration: validate invalid (duplicate number) ----------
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
        errors: ['Duplicate invoice number'], 
      }),
    })

    await s.handleSubmit()
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(
      'This invoice number already exists. Please use a different invoice number.'
    )
    expect(s.form.invoiceNumber).toBe('')
    expect(s.invoiceNumberDuplicate).toBe(true)
    //  No generate call
    expect(fetchSpy).toHaveBeenCalledTimes(1)
  })

  // ---------- Integration: validate invalid (other error) ----------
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

  // ---------- Integration: generate 401 (token expired) ----------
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

  // ----------  Integration: generate duplicate error ----------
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

  // ----------  Integration: generate other error ----------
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

  // ----------  Integration: network error ----------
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
