import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import MyInvoices from '@/views/MyInvoices.vue'

// ================== Hoisted spies (Vitest requires) ==================
const { elMessageSpy, elMessageBoxConfirmSpy, routerPushSpy } = vi.hoisted(() => {
  const msg = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  const confirm = vi.fn(() => Promise.resolve()) // default: user confirms
  const push = vi.fn()
  return { elMessageSpy: msg, elMessageBoxConfirmSpy: confirm, routerPushSpy: push }
})

// ================== Mock Element Plus ==================
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return {
    ...actual,
    ElMessage: elMessageSpy,
    ElMessageBox: { confirm: elMessageBoxConfirmSpy },
  }
})

// ================== Test helpers & globals ==================
const makeInvoice = (overrides = {}) => ({
  invoice_number: overrides.invoice_number ?? '001',
  invoiceNumber: overrides.invoiceNumber ?? '001', // some APIs return this key
  preview_data: overrides.preview_data ?? {
    invoice_number: '001',
    issue_date: '2025-08-09',
    supplier: 'As',
    supplier_email: 'sb-07jii44254460@business.example.com',
    customer: 'Bc',
    customer_email: 'sb-043jdq44107539@personal.example.com',
    items: [{ description: 'x', quantity: 1, unit_price: 10 }],
    subtotal: 10, gst: 1, total: 11, notes: '', terms: '',
  },
  invoice_data: overrides.invoice_data ?? {
    invoiceNumber: '001',
    issueDate: '2025-08-09',
  },
  paypal_invoice_id: overrides.paypal_invoice_id ?? 'PP-123',
  created_at: overrides.created_at ?? '2025-07-31T12:34:56Z',
  status: overrides.status ?? 'DRAFT',
})

const findButtonByText = (wrapper, text) =>
  wrapper.findAll('button').find(b => b.text().trim() === text)

const rowsSelector = '.el-table__body-wrapper tbody tr'

// LocalStorage mock
const localStorageMock = (() => {
  const store = new Map([
    ['access_token', 'token-abc'],
    ['userId', 'user-123'],
  ])
  return {
    getItem: (k) => store.get(k) ?? null,
    setItem: (k, v) => { store.set(k, String(v)) },
    removeItem: (k) => { store.delete(k) },
    clear: () => { store.clear() },
  }
})()

// URL and download mocks
const createObjectURLSpy = vi.fn(() => 'blob:fake')
const revokeObjectURLSpy = vi.fn()

// Minimal DOM anchor behavior for download
let appendChildSpy, removeChildSpy, clickSpy
const setupDownloadDOMSpies = () => {
  appendChildSpy = vi.spyOn(document.body, 'appendChild')
  removeChildSpy = vi.spyOn(document.body, 'removeChild')
  clickSpy = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
}

// ================ fetch router ================
/**
 * We implement one fetch mock that routes by URL + method.
 * It returns realistic payloads used by the component.
 */
const buildFetchMock = () => {
  const calls = [] // keep a log for assertions if needed
  const handler = vi.fn(async (input, init = {}) => {
    const url = typeof input === 'string' ? input : input.url
    const method = (init.method || 'GET').toUpperCase()
    calls.push({ url, method, body: init.body })

    // --- initial & refetch lists ---
    if (url.endsWith('/invoice/pending') && method === 'GET') {
      return okJson({
        data: [
          makeInvoice({ invoice_number: '001', status: 'DRAFT', paypal_invoice_id: 'PP-1' }),
          makeInvoice({ invoice_number: 'INV-002', status: 'SENT', paypal_invoice_id: 'PP-2' }),
        ],
      })
    }
    if (url.endsWith('/invoice/history') && method === 'GET') {
      return okJson({
        data: [
          // history can include statuses not shown by filteredInvoices
          makeInvoice({ invoice_number: 'INV-003', status: 'PAID' }),
          makeInvoice({ invoice_number: 'INV-004', status: 'MARKED_AS_PAID' }),
        ],
      })
    }

    // Refresh endpoint returns different shape
    if (url.endsWith('/invoice/refresh') && method === 'GET') {
      return okJson({
        pending_invoices: [ makeInvoice({ invoice_number: 'INV-010', status: 'DRAFT', paypal_invoice_id: 'PP-10' }) ],
        history_invoices: [ makeInvoice({ invoice_number: 'INV-011', status: 'SENT', paypal_invoice_id: 'PP-11' }) ],
      })
    }

    // --- preview ---
    if (url.endsWith('/invoice/preview') && method === 'POST') {
      return okJson({
        preview: makeInvoice().preview_data,
      })
    }

    // --- send ---
    if (/\/invoice\/send\/PP-1$/.test(url) && method === 'POST') {
      // success for first
      return okJson({ success: true })
    }
    if (/\/invoice\/send\/PP-2$/.test(url) && method === 'POST') {
      // emulate a PayPal error for SENT item try (shouldn't normally click this, but good coverage)
      return errJson(400, {
        details: [{ issue: 'INVALID_REQUEST', description: 'Already sent' }],
        message: 'Already sent',
      })
    }

    // --- mark as paid ---
    if (/\/invoice\/status\/PP-2$/.test(url) && method === 'PUT') {
      return okJson({ success: true })
    }

    // --- reminder data & send ---
    if (/\/invoice\/get-reminder-data\/INV-002$/.test(url) && method === 'GET') {
      return okJson({
        success: true,
        data: {
          customer_email: 'b@example.com',
          default_template: {
            subject: 'Payment Reminder: INV-002',
            body: 'Please pay within 7 days.',
          },
        },
      })
    }
    if (/\/invoice\/send-reminder\/INV-002$/.test(url) && method === 'POST') {
      return okJson({ success: true, message: 'Reminder sent' })
    }

    // --- export/download ---
    if (url.endsWith('/invoice/export') && method === 'POST') {
      return {
        ok: true,
        blob: async () => new Blob(['dummy'], { type: 'application/pdf' }),
      }
    }

    // catch-all -> 404 JSON
    return errJson(404, { message: 'Not Found (test mock)' })
  })

  return { fetchMock: handler, calls }
}

const okJson = (obj) => ({
  ok: true,
  json: async () => obj,
})
const errJson = (status = 400, obj = { error: 'error' }) => ({
  ok: false,
  status,
  json: async () => obj,
})

// ================== Mount factory ==================
const mountMyInvoices = async () => {
  const wrapper = mount(MyInvoices, {
    global: {
      stubs: {
        // Element Plus heavy components can be left as real or stubbed; default works fine with VTU + jsdom
      },
      mocks: {
        $router: { push: routerPushSpy },
      },
      config: {
        // silence potential warnings from Element Plus during tests
        warnHandler: () => {},
      },
    },
    attachTo: document.body, // table virtual scroll sometimes needs attachment
  })
  await flushPromises()
  return wrapper
}

// ================== Lifecycle ==================
let fetchBundle
beforeEach(() => {
  // global mocks
  Object.defineProperty(window, 'localStorage', { value: localStorageMock })
  Object.defineProperty(window, 'URL', {
    value: { createObjectURL: createObjectURLSpy, revokeObjectURL: revokeObjectURLSpy },
    configurable: true,
  })
  setupDownloadDOMSpies()

  fetchBundle = buildFetchMock()
  global.fetch = fetchBundle.fetchMock
})

afterEach(() => {
  vi.clearAllMocks()
})

// ================== Tests ==================
describe('MyInvoices.vue — unit + integration in one file', () => {
  it('loads invoices on mount and renders only allowed statuses (DRAFT/SENT/SCHEDULED/DUE)', async () => {
    const wrapper = await mountMyInvoices()

    // From our mock: pending => 001 (DRAFT), INV-002 (SENT); history => INV-003 (PAID), INV-004 (MARKED_AS_PAID)
    // Allowed = DRAFT, SCHEDULED, DUE, SENT => should render 2 rows (001, INV-002)
    const rows = wrapper.findAll(rowsSelector)
    expect(rows.length).toBe(2)

    // Check some visible columns
    expect(wrapper.text()).toContain('001')
    expect(wrapper.text()).toContain('INV-002')
    expect(wrapper.text()).not.toContain('INV-003') // filtered out
    expect(wrapper.text()).not.toContain('INV-004') // filtered out
  })

  it('filters by invoice number via searchKeyword (computed filteredInvoices)', async () => {
    const wrapper = await mountMyInvoices()
    const input = wrapper.find('.top-bar .el-input input')
    await input.setValue('inv-002')
    await flushPromises()

    const rows = wrapper.findAll(rowsSelector)
    expect(rows.length).toBe(1)
    expect(wrapper.text()).toContain('INV-002')
    expect(wrapper.text()).not.toContain('001')
  })

  it('pagination handlers: handleSizeChange resets to page 1; handleCurrentChange changes currentPage', async () => {
    const wrapper = await mountMyInvoices()
    // call methods directly for unit-ish coverage
    await wrapper.vm.handleSizeChange(10)
    expect(wrapper.vm.pageSize).toBe(10)
    expect(wrapper.vm.currentPage).toBe(1)

    await wrapper.vm.handleCurrentChange(2)
    expect(wrapper.vm.currentPage).toBe(2)
  })

  it('opens preview dialog when clicking "View" (integration)', async () => {
    const wrapper = await mountMyInvoices()

    // Find "View" for the first row
    const viewBtn = wrapper.findAll('button').find(b => b.text().includes('View'))
    expect(viewBtn).toBeTruthy()
    await viewBtn.trigger('click')
    await flushPromises()

    // Preview dialog should be visible and contain preview fields
    expect(wrapper.vm.previewDialogVisible).toBe(true)
    expect(wrapper.text()).toContain('Invoice Preview')
    expect(wrapper.text()).toContain('Invoice Number:')
    expect(wrapper.text()).toContain('Issue Date:')
  })

  it('sends invoice for DRAFT row and refetches (success path)', async () => {
    const wrapper = await mountMyInvoices()

    // set search to 001 to isolate the row
    await wrapper.find('.top-bar .el-input input').setValue('001')
    await flushPromises()

    // Click "Send"
    const sendBtn = wrapper.findAll('button').find(b => b.text().includes('Send'))
    expect(sendBtn).toBeTruthy()
    await sendBtn.trigger('click')
    await flushPromises()

    // Success toast
    expect(elMessageSpy.success).toHaveBeenCalledWith('Invoice sent successfully')

    // After success, fetchInvoices should run again (pending/history called twice total)
    const pendingCalls = fetchBundle.calls.filter(c => c.url.endsWith('/invoice/pending'))
    const historyCalls = fetchBundle.calls.filter(c => c.url.endsWith('/invoice/history'))
    expect(pendingCalls.length).toBeGreaterThanOrEqual(2)
    expect(historyCalls.length).toBeGreaterThanOrEqual(2)
  })

  it('markAsPaid shows confirm, calls PUT, shows success, refetches', async () => {
    const wrapper = await mountMyInvoices()

    // focus to SENT row (INV-002): there should be a "Mark as Paid" button rendered conditionally
    const markBtn = wrapper.findAll('button').find(b => b.text().includes('Mark as Paid'))
    expect(markBtn).toBeTruthy()

    await markBtn.trigger('click')
    await flushPromises()

    // Confirm dialog called
    expect(elMessageBoxConfirmSpy).toHaveBeenCalled()

    // Success toast
    expect(elMessageSpy.success).toHaveBeenCalledWith('Invoice marked as paid successfully')

    // Refetch
    const putCalls = fetchBundle.calls.filter(c => /\/invoice\/status\/PP-2$/.test(c.url) && c.method === 'PUT')
    expect(putCalls.length).toBe(1)
    const pendingCalls = fetchBundle.calls.filter(c => c.url.endsWith('/invoice/pending'))
    expect(pendingCalls.length).toBeGreaterThan(1)
  })

  it('opens Reminder dialog for SENT row, pre-fills fields, and sends with custom_email only when modified', async () => {
    const wrapper = await mountMyInvoices()

    // show SENT row only
    await wrapper.find('.top-bar .el-input input').setValue('INV-002')
    await flushPromises()

    const reminderBtn = wrapper.findAll('button').find(b => b.text().includes('Send') && b.text().includes('Reminder'))
    expect(reminderBtn).toBeTruthy()

    await reminderBtn.trigger('click')
    await flushPromises()

    // Dialog opened and loaded
    expect(wrapper.vm.reminderDialogVisible).toBe(true)
    expect(wrapper.vm.reminderForm.defaultEmail).toBe('b@example.com')
    expect(wrapper.vm.reminderForm.customEmail).toBe('b@example.com')
    expect(wrapper.vm.reminderForm.subject).toContain('INV-002')

    // Modify email so that request adds custom_email
    const emailInput = wrapper.findAll('.el-dialog .el-input input')[0]
    await emailInput.setValue('custom@example.com')

    const sendBtn = wrapper.findAll('.el-dialog button').find(b => b.text().includes('Send Reminder'))
    await sendBtn.trigger('click')
    await flushPromises()

    // Success toast
    expect(elMessageSpy.success).toHaveBeenCalledWith('Reminder sent')

    // Verify payload had custom_email and custom_content
    const reminderCall = fetchBundle.calls.find(c => /\/invoice\/send-reminder\/INV-002$/.test(c.url))
    const body = JSON.parse(reminderCall.body)
    expect(body.custom_email).toBe('custom@example.com')
    expect(body.custom_content.subject).toBe(wrapper.vm.reminderForm.subject)
    expect(body.custom_content.body).toBe(wrapper.vm.reminderForm.body)
  })

  it('clicking top "Refresh" uses /invoice/refresh response structure', async () => {
    const wrapper = await mountMyInvoices()

    const refreshBtn = wrapper.findAll('button').find(b => b.text().trim() === 'Refresh')
    expect(refreshBtn).toBeTruthy()
    await refreshBtn.trigger('click')
    await flushPromises()

    // Toast
    expect(elMessageSpy.success).toHaveBeenCalledWith('Refreshed successfully')

    // New data contains INV-010 (DRAFT) and INV-011 (SENT)
    expect(wrapper.text()).toContain('INV-010')
    expect(wrapper.text()).toContain('INV-011')
  })

  it('download() builds payload and triggers browser download (unit test)', async () => {
    const wrapper = await mountMyInvoices()

    // Call method directly with a MARKED_AS_PAID invoice (not rendered by table)
    const inv = makeInvoice({
      invoice_number: 'INV-100',
      invoice_data: { invoiceNumber: 'INV-100', issueDate: '2025-07-01' },
      paypal_invoice_id: 'PP-100',
      status: 'MARKED_AS_PAID',
    })

    await wrapper.vm.download(inv, 'pdf')
    await flushPromises()

    // Assert export POST called
    const exportCall = fetchBundle.calls.find(c => c.url.endsWith('/invoice/export'))
    expect(exportCall).toBeTruthy()

    // Assert download behavior
    expect(createObjectURLSpy).toHaveBeenCalled()
    expect(appendChildSpy).toHaveBeenCalled()
    expect(clickSpy).toHaveBeenCalled()
    expect(removeChildSpy).toHaveBeenCalled()
  })

  it('handles send() error branch (INVALID_REQUEST -> shows friendly error)', async () => {
    const wrapper = await mountMyInvoices()

    // Filter to SENT row and click "Send Reminder" exists; but we want to try send() on PP-2 to hit error branch
    // So invoke method directly with the SENT invoice that has PP-2.
    const sent = makeInvoice({ invoice_number: 'INV-002', status: 'SENT', paypal_invoice_id: 'PP-2' })
    await wrapper.vm.sendInvoice(sent)
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith(expect.stringContaining('Invalid request - Already sent'))
  })

  it('markAsPaid cancel branch does not show error toast', async () => {
    elMessageBoxConfirmSpy.mockImplementationOnce(() => Promise.reject('cancel'))
    const wrapper = await mountMyInvoices()

    const markBtn = wrapper.findAll('button').find(b => b.text().includes('Mark as Paid'))
    expect(markBtn).toBeTruthy()

    await markBtn.trigger('click')
    await flushPromises()

    // No error toast after cancel
    expect(elMessageSpy.error).not.toHaveBeenCalledWith(expect.stringContaining('Failed to mark invoice as paid'))
  })
})
