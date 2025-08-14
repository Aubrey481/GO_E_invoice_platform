// tests/History.test.js
import { mount, flushPromises } from '@vue/test-utils'
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import History from '@/views/History.vue'

// ================== Hoisted spies (Vitest requires) ==================
const { elMessageSpy } = vi.hoisted(() => {
  const msg = Object.assign(vi.fn(), {
    success: vi.fn(),
    error: vi.fn(),
    warning: vi.fn(),
    info: vi.fn(),
  })
  return { elMessageSpy: msg }
})

// ================== Mock Element Plus ==================
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return {
    ...actual,
    ElMessage: elMessageSpy,
  }
})

// ================== Helpers / Mocks ==================
const okJson = (data) =>
  Promise.resolve({
    ok: true,
    status: 200,
    json: () => Promise.resolve(data),
  })

const okBlob = (bytes = 10) =>
  Promise.resolve({
    ok: true,
    status: 200,
    blob: () => Promise.resolve(new Blob([new Uint8Array(bytes)])),
    text: () => Promise.resolve(''),
  })

const badText = (text = 'error') =>
  Promise.resolve({
    ok: false,
    status: 400,
    text: () => Promise.resolve(text),
  })

let fetchMock

// Mock different invoice data returned by API
const PENDING = [
  { invoice_number: '001', status: 'SENT', created_at: '2025-07-01T10:00:00Z' },
  { invoice_number: '002', status: 'PAID', created_at: '2025-07-02T11:00:00Z', preview_data: { total: '123.4', customer: 'A' } },
]
const HISTORY = [
  { invoice_number: '003', status: 'MARKED_AS_PAID', created_at: '2025-07-03T12:00:00Z', preview_data: { total: '45', customer: 'B' } },
  { invoice_number: '004', status: 'DRAFT', creationTime: '2025-07-04T13:00:00Z' },
]

const REFRESH_PAYLOAD = {
  pending_invoices: [
    { invoice_number: '101', status: 'PAID', created_at: '2025-07-10T10:00:00Z' },
  ],
  history_invoices: [
    { invoice_number: '102', status: 'MARKED_AS_PAID', created_at: '2025-07-11T10:00:00Z' },
    { invoice_number: '103', status: 'SENT', created_at: '2025-07-12T10:00:00Z' },
  ],
}

// Return mock responses according to the request URL
function makeFetchRouter() {
  fetchMock = vi.fn((url, opts = {}) => {
    if (url.includes('/invoice/pending')) return okJson({ data: PENDING })
    if (url.includes('/invoice/history')) return okJson({ data: HISTORY })
    if (url.includes('/invoice/refresh')) return okJson(REFRESH_PAYLOAD)

    if (url.includes('/invoice/preview')) {
      return okJson({
        preview: {
          invoice_number: '002',
          issue_date: '2025-08-02',
          supplier: 'As',
          supplier_email: 'sb-07jii44254460@business.example.com',
          customer: 'Bc',
          customer_email: 'sb-043jdq44107539@personal.example.com',
          items: [{ description: 'Item A', quantity: 2, unit_price: 10 }],
          subtotal: '20',
          gst: '2',
          total: '22',
          notes: 'goods',
          terms: 'Net 7',
        },
      })
    }

    if (url.includes('/invoice/export')) {
      const body = JSON.parse(opts.body || '{}')
      if (!body.invoiceNumber) return badText(JSON.stringify({ error: 'Missing invoice' }))
      if (body.format === 'pdf' || body.format === 'xml') return okBlob(5)
      return badText('Unsupported format')
    }

    return badText('Unknown route')
  })
  global.fetch = fetchMock
}

// Mock browser APIs required for file download
function mockDownloadPlumbing() {
  const createObjectURL = vi.fn(() => 'blob:fake-url')
  const revokeObjectURL = vi.fn()
  Object.defineProperty(window, 'URL', {
    value: { createObjectURL, revokeObjectURL },
    writable: true,
  })

  const originalCreateElement = document.createElement.bind(document)
  const clickSpy = vi.fn()
  vi.spyOn(document, 'createElement').mockImplementation((tagName) => {
    if (tagName === 'a') {
      const a = originalCreateElement('a') // real Node
      a.click = clickSpy
      return a
    }
    return originalCreateElement(tagName)
  })
  return { createObjectURL, revokeObjectURL, clickSpy }
}

// Mock localStorage
function mockLocalStorage() {
  vi.spyOn(window.localStorage.__proto__, 'getItem').mockImplementation((k) =>
    k === 'access_token' ? 'fake-token' : null
  )
}

// Mount History component and wait for async calls to finish
const mountHistory = async (options = {}) => {
  const wrapper = mount(History, {
    global: {
      stubs: {
        'el-dialog': {
          template: `
            <div v-show="modelValue">
              <h3>{{ title }}</h3>
              <slot />
              <slot name="footer" />
            </div>
          `,
          props: ['modelValue', 'title'],
        },
      },
    },
    ...options,
  })
  await flushPromises()
  return wrapper
}

// ================== Test cases ==================
describe('History.vue — unit + integration', () => {
  beforeEach(() => {
    makeFetchRouter()
    mockLocalStorage()
    elMessageSpy.mockClear()
    elMessageSpy.success.mockClear()
    elMessageSpy.error.mockClear()
  })

  afterEach(() => {
    vi.restoreAllMocks()
  })

  // Each "it" below tests a specific feature and flow
  it('loads data on mount, filters only PAID / MARKED_AS_PAID and renders rows (integration)', async () => {
    const wrapper = await mountHistory()

    const urls = fetchMock.mock.calls.map((c) => c[0])
    expect(urls.some((u) => u.includes('/invoice/pending'))).toBe(true)
    expect(urls.some((u) => u.includes('/invoice/history'))).toBe(true)

    const rows = wrapper.findAll('tbody .el-table__row')
    expect(rows.length).toBeGreaterThanOrEqual(2)
    expect(wrapper.text()).toContain('002')
    expect(wrapper.text()).toContain('003')
    expect(wrapper.text()).not.toContain('001')
    expect(wrapper.text()).not.toContain('004')
  })

  it('refresh button calls /invoice/refresh and replaces data (integration)', async () => {
    const wrapper = await mountHistory()
    fetchMock.mockClear()

    await wrapper.find('button').trigger('click')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalled()
    expect(fetchMock.mock.calls[0][0]).toContain('/invoice/refresh')
    expect(elMessageSpy.success).toHaveBeenCalledWith('Refreshed successfully')
    expect(wrapper.text()).toContain('101')
    expect(wrapper.text()).toContain('102')
    expect(wrapper.text()).not.toContain('103')
  })

  it('search filters by invoice number and resets to page 1 (integration)', async () => {
    const wrapper = await mountHistory()

    await wrapper.vm.handleSizeChange(1)
    await flushPromises()

    const input = wrapper.find('.search-input input')
    await input.setValue('003')
    await input.trigger('input')
    await flushPromises()

    expect(wrapper.text()).toContain('003')
    expect(wrapper.text()).not.toContain('002')
    expect(wrapper.vm.currentPage).toBe(1)
  })

  it('pagination handlers update page and size (unit-ish)', async () => {
    const wrapper = await mountHistory()
    expect(wrapper.vm.pageSize).toBe(5)
    expect(wrapper.vm.currentPage).toBe(1)

    await wrapper.vm.handleSizeChange(10)
    expect(wrapper.vm.pageSize).toBe(10)
    expect(wrapper.vm.currentPage).toBe(1)

    await wrapper.vm.handleCurrentChange(2)
    expect(wrapper.vm.currentPage).toBe(2)
  })

  it('getStatusTagType maps SENT->warning, PAID/MARKED_AS_PAID->success, default->info (unit)', async () => {
    const wrapper = await mountHistory()
    expect(wrapper.vm.getStatusTagType('SENT')).toBe('warning')
    expect(wrapper.vm.getStatusTagType('PAID')).toBe('success')
    expect(wrapper.vm.getStatusTagType('MARKED_AS_PAID')).toBe('success')
    expect(wrapper.vm.getStatusTagType('UNKNOWN')).toBe('info')
    expect(wrapper.vm.getStatusTagType(undefined)).toBe('info')
  })

  it('formatCreationTime returns locale string or N/A (unit)', async () => {
    const wrapper = await mountHistory()
    const iso = '2025-07-01T10:00:00Z'
    const out = wrapper.vm.formatCreationTime({ created_at: iso })
    expect(typeof out).toBe('string')
    expect(out).not.toBe('N/A')

    expect(wrapper.vm.formatCreationTime({})).toBe('N/A')
    // Invalid date: JS returns 'Invalid Date'
    expect(wrapper.vm.formatCreationTime({ created_at: 'bad' })).toBe('Invalid Date')
  })

  it('view invoice opens preview dialog with data (integration)', async () => {
    const wrapper = await mountHistory()

    const row = wrapper.findAll('.el-table__row').find((r) => r.text().includes('002'))
    expect(row).toBeTruthy()
    const buttons = row.findAll('button')
    await buttons[0].trigger('click') // View
    await flushPromises()

    expect(wrapper.text()).toContain('Invoice Preview')
    expect(wrapper.text()).toContain('Invoice Number:')
    expect(wrapper.text()).toContain('002')
    expect(wrapper.text()).toContain('As')
    expect(wrapper.text()).toContain('Bc')
  })

  it('view invoice shows error if missing invoice number (integration)', async () => {
    const wrapper = await mountHistory()
    const bad = { status: 'PAID' }
    await wrapper.vm.viewInvoice(bad)
    expect(elMessageSpy.error).toHaveBeenCalledWith('Invoice number is missing. Cannot preview.')
  })

  it('download PDF triggers blob save flow (integration)', async () => {
    const wrapper = await mountHistory()
    const { createObjectURL, revokeObjectURL, clickSpy } = mockDownloadPlumbing()

    const row = wrapper.findAll('.el-table__row').find((r) => r.text().includes('002'))
    const buttons = row.findAll('button')
    await buttons[1].trigger('click') // Download PDF
    await flushPromises()

    expect(fetchMock).toHaveBeenCalled()
    const call = fetchMock.mock.calls.find((c) => String(c[0]).includes('/invoice/export'))
    expect(call).toBeTruthy()
    expect(createObjectURL).toHaveBeenCalled()
    expect(clickSpy).toHaveBeenCalled()
    expect(revokeObjectURL).toHaveBeenCalled()
    expect(elMessageSpy.success).toHaveBeenCalledWith('PDF downloaded successfully')
  })

  it('download XML error path shows friendly message (integration)', async () => {
    makeFetchRouter()
    fetchMock.mockImplementation((url, opts) => {
      if (url.includes('/invoice/pending')) return okJson({ data: PENDING })
      if (url.includes('/invoice/history')) return okJson({ data: HISTORY })
      if (url.includes('/invoice/refresh')) return okJson(REFRESH_PAYLOAD)
      if (url.includes('/invoice/export')) return badText(JSON.stringify({ error: 'Backend failed' }))
      if (url.includes('/invoice/preview')) return okJson({ preview: {} })
      return badText('unknown')
    })
    mockLocalStorage()
    const wrapper = await mountHistory()
    mockDownloadPlumbing()

    const row = wrapper.findAll('.el-table__row').find((r) => r.text().includes('002'))
    const buttons = row.findAll('button')
    await buttons[2].trigger('click') // Download XML
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalled()
    const lastCallArg = elMessageSpy.error.mock.calls.at(-1)[0]
    expect(lastCallArg).toMatch(/Download XML failed: Backend failed/)
  })

  it('handles empty blob (integration)', async () => {
    makeFetchRouter()
    fetchMock.mockImplementation((url, opts) => {
      if (url.includes('/invoice/pending')) return okJson({ data: PENDING })
      if (url.includes('/invoice/history')) return okJson({ data: HISTORY })
      if (url.includes('/invoice/refresh')) return okJson(REFRESH_PAYLOAD)
      if (url.includes('/invoice/export')) {
        return Promise.resolve({
          ok: true,
          status: 200,
          blob: () => Promise.resolve(new Blob([])),
          text: () => Promise.resolve(''),
        })
      }
      if (url.includes('/invoice/preview')) return okJson({ preview: {} })
      return badText('unknown')
    })
    mockLocalStorage()
    const wrapper = await mountHistory()
    mockDownloadPlumbing()

    const row = wrapper.findAll('.el-table__row').find((r) => r.text().includes('002'))
    const buttons = row.findAll('button')
    await buttons[1].trigger('click') // Download PDF
    await flushPromises()

    expect(elMessageSpy.error).toHaveBeenCalledWith('Downloaded file is empty')
  })

  it('shows loading while fetching (unit-ish)', async () => {
    const slow = new Promise((resolve) =>
      setTimeout(() => resolve({ ok: true, json: () => Promise.resolve({ data: PENDING }) }), 20)
    )
    fetchMock.mockImplementationOnce(() => slow) // /pending
    fetchMock.mockImplementationOnce(() => okJson({ data: HISTORY })) // /history

    const wrapper = mount(History)
    expect(wrapper.vm.loading).toBe(true)
    await flushPromises()
    expect(wrapper.vm.loading).toBe(false)
  })
})