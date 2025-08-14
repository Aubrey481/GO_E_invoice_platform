<template>
  <div class="my-invoices-page">
    <!--  Top search & refresh bar -->
    <div class="top-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="Search by Invoice Number"
        clearable
        class="search-input"
      />
      <el-button type="primary" @click="fetchSendHistory">Refresh</el-button>
    </div>

    <!-- Invoice table -->
    <el-table
      :data="paginatedInvoices"
      :row-key="row => row.invoice_number || row.invoiceNumber"
      class="no-border-table"
      :border="false"
      style="width: 100%; margin-top: 20px"
      v-loading="loading"
    >
      <template #empty>
        <el-empty description="No sent invoices found" />
      </template>

      <!-- Invoice number -->
      <el-table-column label="Invoice Number">
        <template #default="scope">
          {{ scope.row.invoice_number || scope.row.invoiceNumber || 'N/A' }}
        </template>
      </el-table-column>
      
      <!--  Customer -->
      <el-table-column label="Customer">
        <template #default="scope">
          {{ scope.row.preview_data?.customer || scope.row.customer || 'N/A' }}
        </template>
      </el-table-column>
      
      <!--  Total amount -->
      <el-table-column label="Total Amount">
        <template #default="scope">
          ${{ parseFloat(scope.row.preview_data?.total || scope.row.totalAmount || 0).toFixed(2) }}
        </template>
      </el-table-column>
      
      <!-- Creation time -->
      <el-table-column label="Creation Time">
        <template #default="scope">
          {{ formatCreationTime(scope.row) }}
        </template>
      </el-table-column>

      <!-- Status tag -->
      <el-table-column label="Status">
        <template #default="scope">
          <el-tag :type="getStatusTagType(scope.row.status)">
            {{ scope.row.status || 'N/A' }}
          </el-tag>
        </template>
      </el-table-column>

      <!--  Action buttons -->
      <el-table-column label="Operation">
        <template #default="scope">
          <div style="display: flex; flex-direction: column; gap: 6px; margin-right: 30px;">
            <el-button size="small" style="width: 120px; margin-left: 10px;" @click="viewInvoice(scope.row)">View</el-button>
            <el-button size="small" style="width: 120px; margin-left: 10px;" type="primary" @click="download(scope.row, 'pdf')">Download PDF</el-button>
            <el-button size="small" style="width: 120px; margin-left: 10px;" type="info" @click="download(scope.row, 'xml')">Download XML</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!--  Pagination -->
    <el-pagination
      v-model:current-page="currentPage"
      v-model:page-size="pageSize"
      :page-sizes="[5, 10, 20, 50]"
      :total="filteredInvoices.length"
      layout="total, sizes, prev, pager, next, jumper"
      style="margin-top: 20px; text-align: center"
      @size-change="handleSizeChange"
      @current-change="handleCurrentChange"
    />

    <!--  Invoice preview dialog -->
    <el-dialog
      v-model="previewDialogVisible"
      title="Invoice Preview"
      width="600px"
    >
      <div v-if="previewData">
        <!-- Invoice preview content -->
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
  </div>
</template>

<script setup>
// ========== State ==========
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'

const invoices = ref([]) //  invoice data
const loading = ref(false) // loading status
const searchKeyword = ref('') // search keyword
const previewDialogVisible = ref(false) //  preview dialog visible
const previewData = ref(null) //  preview data

// Pagination
const currentPage = ref(1)
const pageSize = ref(5)

// Get auth headers
const getAuthHeaders = () => {
  const token = localStorage.getItem('access_token')
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  }
}

//  Load sent history data
const loadHistoryData = async () => {
  loading.value = true
  try {
    // Load data without refreshing PayPal status 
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
    if (pendingRes.ok && historyRes.ok) {
      //  Only show paid or marked as paid
      const allInvoices = [
        ...(pendingData.data || []), 
        ...(historyData.data || [])
      ]
      
      // Filter to show only paid or marked as paid invoices
      invoices.value = allInvoices.filter(invoice =>
        ['PAID', 'MARKED_AS_PAID'].includes(invoice.status)
      )
    } else {
      throw new Error('Failed to fetch invoice data')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to load send history: ' + err.message)
  } finally {
    loading.value = false
  }
}

// Refresh data
const fetchSendHistory = async () => {
  loading.value = true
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
        
        // Filter to show only paid or marked as paid invoices
        invoices.value = allInvoices.filter(invoice =>
          ['PAID', 'MARKED_AS_PAID'].includes(invoice.status)
        )
      } else {
        await loadHistoryData()
      }

      ElMessage.success('Refreshed successfully')
    } else {
      throw new Error('Refresh request failed')
    }
  } catch (err) {
    console.error(err)
    ElMessage.error('Failed to refresh send history: ' + err.message)
  } finally {
    loading.value = false
  }
}

// Format creation time
const formatCreationTime = (invoice) => {
  const time = invoice.created_at || invoice.creationTime
  if (!time) return 'N/A'
  try {
    return new Date(time).toLocaleString()
  } catch (e) {
    return time
  }
}
// Status tag type
const getStatusTagType = (status) => {
  switch (status) {
    case 'SENT':
      return 'warning'
    case 'PAID':
      return 'success'
    case 'MARKED_AS_PAID':
      return 'success'
    default:
      return 'info'
  }
}

//View invoice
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

// Download invoice
const download = async (invoice, format) => {
  try {
    // Only send invoice number and format
    const exportData = {
      invoiceNumber: invoice.invoice_number || invoice.invoiceNumber,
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

    console.log('Export response status:', response.status)

    if (response.ok) {
      const blob = await response.blob()
      console.log('Blob size:', blob.size)
      
      if (blob.size === 0) {
        ElMessage.error('Downloaded file is empty')
        return
      }

      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      const filename = `invoice_${invoice.invoice_number || invoice.invoiceNumber}.${format}`
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
      
      ElMessage.success(`${format.toUpperCase()} downloaded successfully`)
    } else {
      const errorText = await response.text()
      console.error('Export error response:', errorText)
      
      let errorMessage
      try {
        const errorData = JSON.parse(errorText)
        errorMessage = errorData.error || errorData.message || 'Download failed'
      } catch (e) {
        errorMessage = errorText || 'Download failed'
      }
      throw new Error(errorMessage)
    }
  } catch (err) {
    console.error('Download error:', err)
    ElMessage.error(`Download ${format.toUpperCase()} failed: ` + err.message)
  }
}

// Filter by search
const filteredInvoices = computed(() => {
  const keyword = searchKeyword.value.trim().toLowerCase()
  if (!keyword) return invoices.value
  return invoices.value.filter(invoice => {
    const invoiceNumber = (invoice.invoice_number || invoice.invoiceNumber || '').toLowerCase()
    return invoiceNumber.includes(keyword)
  })
})

// Paginated data
const paginatedInvoices = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filteredInvoices.value.slice(start, end)
})

// Pagination events
const handleSizeChange = (val) => {
  pageSize.value = val
  currentPage.value = 1 
}

const handleCurrentChange = (val) => {
  currentPage.value = val
}

// Reset page on search change
watch(searchKeyword, () => {
  currentPage.value = 1
})
//  Load data on mount
onMounted(loadHistoryData)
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
</style>