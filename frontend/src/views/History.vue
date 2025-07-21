<template>
  <div class="my-invoices-page">
    <div class="top-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="Search by Invoice Number"
        clearable
        class="search-input"
      />
      <el-button type="primary" @click="fetchSendHistory">Refresh</el-button>
    </div>

    <el-table
      :data="filteredInvoices"
      :row-key="row => row.invoice_number || row.invoiceNumber"
      class="no-border-table"
      :border="false"
      style="width: 100%; margin-top: 20px"
      v-loading="loading"
    >
      <template #empty>
        <el-empty description="No sent invoices found" />
      </template>

      <el-table-column label="Invoice Number">
        <template #default="scope">
          {{ scope.row.invoice_number || scope.row.invoiceNumber || 'N/A' }}
        </template>
      </el-table-column>
      
      <el-table-column label="Customer">
        <template #default="scope">
          {{ scope.row.preview_data?.customer || scope.row.customer || 'N/A' }}
        </template>
      </el-table-column>
      
      <el-table-column label="Total Amount">
        <template #default="scope">
          ${{ parseFloat(scope.row.preview_data?.total || scope.row.totalAmount || 0).toFixed(2) }}
        </template>
      </el-table-column>
      
      <el-table-column label="Creation Time">
        <template #default="scope">
          {{ formatCreationTime(scope.row) }}
        </template>
      </el-table-column>

      <el-table-column label="Status">
        <template #default="scope">
          <el-tag :type="getStatusTagType(scope.row.status)">
            {{ scope.row.status || 'N/A' }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="Operation">
        <template #default="scope">
          <el-button size="small" @click="viewInvoice(scope.row)">View</el-button>
          <el-button size="small" type="primary" @click="download(scope.row, 'pdf')">Download PDF</el-button>
          <el-button size="small" type="info" @click="download(scope.row, 'xml')">Download XML</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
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

const fetchSendHistory = async () => {
  loading.value = true
  try {
    // 获取所有已发送和已完成的发票（包括 SENT, PAID, MARKED_AS_PAID）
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
      // 合并数据并过滤出已发送和已完成的发票
      const allInvoices = [
        ...(pendingData.data || []), 
        ...(historyData.data || [])
      ]
      
      // 只显示已发送、已支付或标记为已支付的发票
      invoices.value = allInvoices.filter(invoice =>
        ['SENT', 'PAID', 'MARKED_AS_PAID'].includes(invoice.status)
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

const formatCreationTime = (invoice) => {
  const time = invoice.created_at || invoice.creationTime
  if (!time) return 'N/A'
  try {
    return new Date(time).toLocaleString()
  } catch (e) {
    return time
  }
}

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

const viewInvoice = async (invoice) => {
  console.log('查看发票:', invoice)

  // 如果有 form_data，使用预览接口
  if (invoice.form_data && typeof invoice.form_data === 'object') {
    try {
      const res = await fetch('http://localhost:5020/invoice/preview', {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify(invoice.form_data),
        credentials: 'include'
      })

      const result = await res.json()
      if (res.ok) {
        // 这里可以显示预览弹窗，或者跳转到预览页面
        const invoiceNumber = invoice.invoice_number || invoice.invoiceNumber
        window.location.href = `/preview?invoiceNumber=${invoiceNumber}`
      } else {
        throw new Error(result.error || 'Preview failed')
      }
    } catch (err) {
      console.error(err)
      ElMessage.error('Failed to load invoice preview: ' + err.message)
    }
  } else {
    // 直接跳转到预览页面
    const invoiceNumber = invoice.invoice_number || invoice.invoiceNumber
    window.location.href = `/preview?invoiceNumber=${invoiceNumber}`
  }
}

const download = async (invoice, format) => {
  try {
    const invoiceNumber = invoice.invoice_number || invoice.invoiceNumber
    if (!invoiceNumber) {
      ElMessage.error('Invoice number not found')
      return
    }

    const response = await fetch('http://localhost:5020/invoice/export', {
      method: 'POST',
      headers: getAuthHeaders(),
      body: JSON.stringify({
        invoiceNumber: invoiceNumber,
        format
      }),
      credentials: 'include'
    })

    if (response.ok) {
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      const filename = `invoice_${invoiceNumber}.${format}`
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
  if (!keyword) return invoices.value
  return invoices.value.filter(invoice => {
    const invoiceNumber = (invoice.invoice_number || invoice.invoiceNumber || '').toLowerCase()
    return invoiceNumber.includes(keyword)
  })
})

onMounted(fetchSendHistory)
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