<template>
  <div class="my-invoices-page">
    <!--  Top search & refresh bar -->
    <div class="top-bar">
      <el-input v-model="searchKeyword" placeholder="Search by Invoice Number" clearable class="search-input" />
      <el-button type="primary" @click="refreshInvoices">Refresh</el-button>
    </div>

    <!-- Invoices table -->
    <el-table :data="paginatedInvoices" :row-key="row => row.invoiceNumber" class="no-border-table" :border="false"
      style="width: 100%; margin-top: 20px" v-loading="loading">
      <template #empty>
        <el-empty description="No invoices found" />
      </template>

      <!-- Invoice Number -->
      <el-table-column prop="invoice_number" label="Invoice Number" />

      <!-- Customer -->
      <el-table-column label="Customer">
        <template #default="scope">
          {{ scope.row.preview_data?.customer || 'N/A' }}
        </template>
      </el-table-column>

      <!-- Total Amount -->
      <el-table-column label="Total Amount">
        <template #default="scope">
          ${{ scope.row.preview_data?.total || 0 }}
        </template>
      </el-table-column>

      <!-- Creation Time -->
      <el-table-column label="Creation Time">
        <template #default="scope">
          {{ new Date(scope.row.created_at).toLocaleString() }}
        </template>
      </el-table-column>

      <!-- Status & Mark as Paid -->
      <el-table-column label="Status" width="200">
        <template #default="scope">
          <span>{{ scope.row.status || 'N/A' }}</span>
          <el-button v-if="scope.row.status === 'SENT'" size="small" type="success" @click="markAsPaid(scope.row)"
            style="margin-left: 10px;">
            Mark as Paid
          </el-button>
        </template>
      </el-table-column>

      <!-- Operation buttons -->
      <el-table-column label="Operation" width="280">
        <template #default="scope">
          <div style="display: flex; gap: 8px;">
            <el-button size="small" @click="viewInvoice(scope.row)" style="width: 80px;">View</el-button>
            <template v-if="scope.row.status === 'DRAFT'">
              <el-button size="small" type="success" @click="sendInvoice(scope.row)"
                style="width: 120px;">Send</el-button>
            </template>
            <template v-else-if="scope.row.status === 'SENT'">
              <el-button size="small" type="warning" @click="openReminderDialog(scope.row)" style="width: 120px;">Send
                Reminder</el-button>
            </template>
            <template v-else-if="['PAID', 'MARKED_AS_PAID'].includes(scope.row.status)">
              <el-button size="small" type="primary" @click="download(scope.row, 'pdf')">Download PDF</el-button>
              <el-button size="small" type="info" @click="download(scope.row, 'xml')">Download XML</el-button>
            </template>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!--Pagination -->
    <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :page-sizes="[5, 10, 20, 30, 50]"
      :small="false" :background="true" layout="total, sizes, prev, pager, next, jumper"
      :total="filteredInvoices.length" @size-change="handleSizeChange" @current-change="handleCurrentChange"
      class="pagination-container" />
  </div>

  <!-- Invoice Preview Dialog -->
  <el-dialog v-model="previewDialogVisible" title="Invoice Preview" width="600px">
    <div v-if="previewData">
      <!-- Invoice detail info -->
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
      <p v-if="previewData.payment_term"><strong>Payment Term:</strong> {{ previewData.payment_term.term_type }} (Due:
        {{
          previewData.payment_term.due_date }})</p>
    </div>
    <template #footer>
      <el-button @click="previewDialogVisible = false">Close</el-button>
    </template>
  </el-dialog>

  <!-- Send Reminder Dialog -->
  <el-dialog v-model="reminderDialogVisible" title="Send Payment Reminder" width="700px">
    <div v-loading="reminderLoading">
      <!--  Reminder form -->
      <el-form :model="reminderForm" label-width="120px">
        <el-form-item label="Send To:">
          <div style="display: flex; align-items: center; width: 100%;">
            <el-input v-model="reminderForm.customEmail" placeholder="Enter customer email" style="flex: 1;"
              clearable />

            <el-text type="info" style="margin-left: 10px; white-space: nowrap;">
              Default: {{ reminderForm.defaultEmail }}
            </el-text>
          </div>
          <el-text type="info" size="small" style="display: block; margin-top: 5px;">
            You can modify the email address or keep the default customer email
          </el-text>
        </el-form-item>

        <el-form-item label="Subject:">
          <el-input v-model="reminderForm.subject" />
        </el-form-item>

        <el-form-item label="Message:">
          <el-input v-model="reminderForm.body" type="textarea" :rows="12" />
        </el-form-item>
      </el-form>
    </div>
    <template #footer>
      <el-button @click="reminderDialogVisible = false">Cancel</el-button>
      <el-button type="primary" @click="sendReminder" :loading="reminderLoading">Send Reminder</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
// Vue API
import { ref, computed, onMounted, reactive } from 'vue'
// Message & MessageBox
import { ElMessage, ElMessageBox } from 'element-plus'

// Invoice data & state
const invoices = ref([])
const loading = ref(false)
const searchKeyword = ref('')

// Pagination
const currentPage = ref(1)
const pageSize = ref(5)

// Reminder dialog data
const reminderDialogVisible = ref(false)
const reminderLoading = ref(false)
const currentReminderInvoice = ref(null)
const reminderForm = reactive({
  defaultEmail: '',
  customEmail: '',
  subject: '',
  body: ''
})
// Get auth headers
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
      console.error('Send error response:', result)
      
      // Check for specific PayPal error details
      const issue = result.details?.[0]?.issue
      const description = result.details?.[0]?.description
      const errorMessage = result.error || result.message || 'Unknown error'

      if (issue === 'USER_NOT_FOUND') {
        ElMessage.error('Send failed: The supplier email of this invoice is not registered with PayPal')
      } else if (issue === 'INVALID_REQUEST') {
        ElMessage.error('Send failed: Invalid request - ' + (description || errorMessage))
      } else if (issue === 'RESOURCE_NOT_FOUND') {
        ElMessage.error('Send failed: Invoice not found in PayPal')
      } else if (issue === 'INVALID_TOKEN') {
        ElMessage.error('Send failed: Authentication error with PayPal')
      } else {
        ElMessage.error('Send failed: ' + (description || errorMessage))
      }

      console.error('Send error details:', result)
    }
  } catch (err) {
    console.error('Failed to send invoice:', err)
    ElMessage.error('Failed to send invoice. Please check your network or try again later.')
  }

}

const markAsPaid = async (invoice) => {
  try {
    await ElMessageBox.confirm(
      'Are you sure you want to mark this invoice as paid?',
      'Confirm Mark as Paid',
      {
        confirmButtonText: 'Yes',
        cancelButtonText: 'Cancel',
        type: 'warning',
      }
    )

    const res = await fetch(`http://localhost:5020/invoice/status/${invoice.paypal_invoice_id}`, {
      method: 'PUT',
      headers: getAuthHeaders(),
      body: JSON.stringify({ status: 'MARKED_AS_PAID' }),
      credentials: 'include'
    })

    const result = await res.json()
    if (res.ok) {
      ElMessage.success('Invoice marked as paid successfully')
      await fetchInvoices()
    } else {
      throw new Error(result.error || 'Update failed')
    }
  } catch (err) {
    if (err !== 'cancel') {
      console.error(err)
      ElMessage.error('Failed to mark invoice as paid: ' + err.message)
    }
  }
}

const openReminderDialog = async (invoice) => {
  currentReminderInvoice.value = invoice
  reminderLoading.value = true
  reminderDialogVisible.value = true

  try {
    const invoiceNumber = invoice.invoice_number || invoice.invoiceNumber
    const res = await fetch(`http://localhost:5020/invoice/get-reminder-data/${invoiceNumber}`, {
      method: 'GET',
      headers: getAuthHeaders(),
      credentials: 'include'
    })

    const result = await res.json()
    if (res.ok && result.success) {
      const data = result.data
      reminderForm.defaultEmail = data.customer_email
      reminderForm.customEmail = data.customer_email // Pre-fill with default email
      reminderForm.subject = data.default_template.subject
      reminderForm.body = data.default_template.body
    } else {
      throw new Error(result.error || 'Failed to load reminder data')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to load reminder information: ' + err.message)
    reminderDialogVisible.value = false
  } finally {
    reminderLoading.value = false
  }
}

const sendReminder = async () => {
  if (!currentReminderInvoice.value) return

  reminderLoading.value = true
  try {
    const invoiceNumber = currentReminderInvoice.value.invoice_number || currentReminderInvoice.value.invoiceNumber
    const requestBody = {}

    // Only add custom_email if user modified it from the default
    if (reminderForm.customEmail.trim() && reminderForm.customEmail.trim() !== reminderForm.defaultEmail) {
      requestBody.custom_email = reminderForm.customEmail.trim()
    }

    // Only add custom_content if user modified the default
    if (reminderForm.subject || reminderForm.body) {
      requestBody.custom_content = {
        subject: reminderForm.subject,
        body: reminderForm.body
      }
    }

    const res = await fetch(`http://localhost:5020/invoice/send-reminder/${invoiceNumber}`, {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify(requestBody),
      credentials: 'include'
    })

    const result = await res.json()
    if (res.ok && result.success) {
      ElMessage.success(result.message)
      reminderDialogVisible.value = false
    } else {
      throw new Error(result.error || 'Failed to send reminder')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to send reminder: ' + err.message)
  } finally {
    reminderLoading.value = false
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

// Computed property for paginated data
const paginatedInvoices = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredInvoices.value.slice(start, end)
})

// Pagination handlers
const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1 // Reset to first page when page size changes
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}
onMounted(fetchInvoices)
</script>

<style scoped>
/*  Page styles */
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

.no-border-table :deep(.el-table__header th) {
  color: #000000 !important;
  font-weight: bold !important;
}

.no-border-table :deep(.el-table__row) {
  height: 70px !important;
}

.no-border-table :deep(.el-table__cell) {
  padding: 20px 12px !important;
}

.no-border-table :deep(.el-table__row:not(:last-child)) {
  border-bottom: 8px solid transparent !important;
}

.no-border-table :deep(.el-table__cell) {
  vertical-align: middle;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}
</style>