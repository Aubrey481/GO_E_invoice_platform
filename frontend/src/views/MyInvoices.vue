<template>
  <div class="my-invoices-page">
    <div class="top-bar">
      <el-input v-model="searchKeyword" placeholder="Search by Invoice Number" clearable class="search-input" />
      <el-button type="primary" @click="refreshInvoices">Refresh</el-button>
    </div>

    <el-table :data="filteredInvoices" :row-key="row => row.invoiceNumber" class="no-border-table" :border="false"
      style="width: 100%; margin-top: 20px" v-loading="loading">
      <template #empty>
        <el-empty description="No invoices found" />
      </template>

      <el-table-column prop="invoice_number" label="Invoice Number" />

      <el-table-column label="Customer">
        <template #default="scope">
          {{ scope.row.preview_data?.customer || 'N/A' }}
        </template>
      </el-table-column>

      <el-table-column label="Total Amount">
        <template #default="scope">
          ${{ scope.row.preview_data?.total || 0 }}
        </template>
      </el-table-column>

      <el-table-column label="Creation Time">
        <template #default="scope">
          {{ new Date(scope.row.created_at).toLocaleString() }}
        </template>
      </el-table-column>

      <el-table-column label="Status">
        <template #default="scope">
          {{ scope.row.status || 'N/A' }}
        </template>
      </el-table-column>

      <el-table-column label="Operation">
        <template #default="scope">
          <el-button size="small" @click="viewInvoice(scope.row)">View</el-button>
          <template v-if="scope.row.status === 'DRAFT'">
            <el-button size="small" type="success" @click="sendInvoice(scope.row)">Send</el-button>
          </template>
          <template v-else-if="['PAID', 'MARKED_AS_PAID'].includes(scope.row.status)">
            <el-button size="small" type="primary" @click="download(scope.row, 'pdf')">Download PDF</el-button>
            <el-button size="small" type="info" @click="download(scope.row, 'xml')">Download XML</el-button>
          </template>
        </template>
      </el-table-column>

    </el-table>
  </div>
  <el-dialog
    v-model="previewDialogVisible"
    title="Invoice Preview"
    width="600px"
  >
    <div v-if="previewData">
      <p><strong>Invoice Number:</strong> {{ previewData.invoice_number }}</p>
      <p><strong>Issue Date:</strong> {{ previewData.issue_date }}</p>
      <p><strong>Supplier:</strong> {{ previewData.supplier }} ({{ previewData.supplier_email }})</p>
      <p><strong>Customer:</strong> {{ previewData.customer }} ({{ previewData.customer_email }})</p>
      <p><strong>Items:</strong></p>
      <ul>
        <li v-for="(item, index) in previewData.items" :key="index">
          {{ item.description }} - {{ item.quantity }} x ${{ item.unit_price }}
        </li>
      </ul>
      <p><strong>Subtotal:</strong> ${{ previewData.subtotal }}</p>
      <p><strong>GST:</strong> ${{ previewData.gst }}</p>
      <p><strong>Total:</strong> ${{ previewData.total }}</p>
      <p><strong>Notes:</strong> {{ previewData.notes }}</p>
      <p><strong>Terms:</strong> {{ previewData.terms }}</p>
      <p v-if="previewData.payment_term"><strong>Payment Term:</strong> {{ previewData.payment_term.term_type }} (Due: {{ previewData.payment_term.due_date }})</p>
      
    </div>
    <template #footer>
      <el-button @click="previewDialogVisible = false">Close</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

const invoices = ref([])
const loading = ref(false)
const searchKeyword = ref('')

const getAuthHeaders = () => {
  const token = localStorage.getItem('access_token')
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  }
}

const fetchInvoices = async () => {
  loading.value = true
  const userId = localStorage.getItem('userId')
  console.log('当前用户 ID:', userId)

  try {
    const [pendingRes, historyRes] = await Promise.all([
      fetch('http://localhost:5020/invoice/pending', {
        method: 'GET',
        headers: getAuthHeaders(),
        credentials: 'include'
      }),
      fetch('http://localhost:5020/invoice/history', {
        method: 'GET',
        headers: getAuthHeaders(),
        credentials: 'include'
      })
    ])

    const pendingData = await pendingRes.json()
    const historyData = await historyRes.json()

    console.log('pendingData:', pendingData)
    console.log('pendingData.data:', pendingData.data)
    console.log('historyData:', historyData)
    console.log('historyData.data:', historyData.data)

    const allInvoices = [...(pendingData.data || []), ...(historyData.data || [])]
    invoices.value = allInvoices

    // invoices.value = allInvoices.filter(inv => {
    //   const invoiceUserId = inv?.user_id || inv?.invoice?.user_id
    //   return invoiceUserId && String(invoiceUserId) === userId
    // })

  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to load invoices: ' + err.message)
  } finally {
    loading.value = false
  }
}

const refreshInvoices = async () => {
  try {
    const res = await fetch('http://localhost:5020/invoice/refresh', {
      method: 'GET',
      headers: getAuthHeaders(),
      credentials: 'include'
    })

    if (res.ok) {
      const result = await res.json()
      
      // Use the data returned from refresh endpoint directly
      if (result.pending_invoices && result.history_invoices) {
        const allInvoices = [...result.pending_invoices, ...result.history_invoices]
        invoices.value = allInvoices
      } else {
        // Fallback to fetching invoices if new data structure not available
        await fetchInvoices()
      }
      
      ElMessage.success('Refreshed successfully')
    } else {
      throw new Error('Refresh request failed')
    }
  } catch (err) {
    ElMessage.error('Refresh failed: ' + err.message)
  }
}

const previewDialogVisible = ref(false)
const previewData = ref(null)

const viewInvoice = async (invoice) => {
  try {
    // Always use invoice number for preview
    const invoiceNumber = invoice.invoice_number || invoice.invoiceNumber
    if (!invoiceNumber) {
      ElMessage.error('Invoice number is missing. Cannot preview.')
      return
    }
    const res = await fetch('http://localhost:5020/invoice/preview', {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({ invoiceNumber }),
      credentials: 'include'
    })

    const result = await res.json()
    if (res.ok) {
      previewData.value = result.preview
      previewDialogVisible.value = true
      return
    } else {
      throw new Error(result.error || 'Preview failed')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to load invoice preview: ' + err.message)
  }
}

const sendInvoice = async (invoice) => {
  console.log('准备发送发票:', invoice)

  if (!invoice.paypal_invoice_id) {
    ElMessage.error('Unable to send: missing invoice ID')
    return
  }

  try {
    const res = await fetch(`http://localhost:5020/invoice/send/${invoice.paypal_invoice_id}`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        send_to_recipient: true,
        send_to_invoicer: false,
      }),
      credentials: 'include'
    })

    const result = await res.json()
    if (res.ok) {
      ElMessage.success('Invoice sent successfully')
      await fetchInvoices()
    } else {
      throw new Error(result.error || 'Send failed')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to send invoice: ' + err.message)
  }
}

const download = async (invoice, format) => {
  try {
    // Always include a valid invoice number for export
    const exportData = {
      ...(invoice.invoice_data || {}),
      invoiceNumber: (invoice.invoice_data?.invoiceNumber || invoice.invoice_number || invoice.invoiceNumber || invoice.preview_data?.invoice_number || ''),
      issueDate: (invoice.invoice_data?.issueDate || invoice.issue_date || invoice.preview_data?.issue_date || ''),
      paypal_invoice_id: invoice.paypal_invoice_id || '',
      format
    }
    if (!exportData.invoiceNumber) {
      ElMessage.error('Invoice number is missing. Cannot export.')
      return
    }
    const response = await fetch('http://localhost:5020/invoice/export', {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(exportData),
      credentials: 'include'
    })

    if (response.ok) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      const filename = `invoice_${invoice.invoiceNumber}.${format}`
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } else {
      const error = await response.json()
      throw new Error(error.message || `Download failed`)
    }
  } catch (err) {
    ElMessage.error(`Download ${format.toUpperCase()} failed: ` + err.message)
  }
}

const filteredInvoices = computed(() => {
  const keyword = searchKeyword.value.trim().toLowerCase()
  // Only show DRAFT, SCHEDULED, DUE, SENT in MyInvoices
  const allowedStatuses = ['DRAFT', 'SCHEDULED', 'DUE', 'SENT']
  let filtered = invoices.value.filter(invoice => allowedStatuses.includes(invoice.status))
  if (!keyword) return filtered
  return filtered.filter(invoice => {
    const invoiceNumber = (invoice.invoice_number || invoice.invoiceNumber || '').toLowerCase()
    return invoiceNumber.includes(keyword)
  })
})

onMounted(fetchInvoices)
</script>

<style scoped>
.my-invoices-page {
  padding: 20px;
}

.top-bar {
  display: flex;
  align-items: center;
  gap: 10px;
}

.search-input {
  width: 250px;
}

/* 移除所有边框线 */
.no-border-table :deep(.el-table__inner-wrapper),
.no-border-table :deep(.el-table__header-wrapper),
.no-border-table :deep(.el-table__body-wrapper),
.no-border-table :deep(th),
.no-border-table :deep(td),
.no-border-table :deep(.el-table__cell),
.no-border-table :deep(.el-table__row),
.no-border-table :deep(.el-table__border),
.no-border-table :deep(.el-table__row > td) {
  border: none !important;
  border-bottom: none !important;
  border-right: none !important;
}

.no-border-table :deep(.el-table__row) {
  border-bottom: none !important;
}

/* 表头文字黑色加粗 */
.no-border-table :deep(.el-table__header th) {
  color: #000000 !important;
  font-weight: bold !important;
}
</style>