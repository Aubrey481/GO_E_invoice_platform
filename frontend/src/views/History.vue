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
        :row-key="row => row.invoiceNumber"
        class="no-border-table"
        :border="false"
        style="width: 100%; margin-top: 20px"
        v-loading="loading"
      >
        <template #empty>
          <el-empty description="No sent invoices found" />
        </template>
  
        <el-table-column prop="invoiceNumber" label="Invoice Number" />
        <el-table-column prop="customer" label="Customer" />
        <el-table-column prop="totalAmount" label="Total Amount">
          <template #default="scope">
            ${{ parseFloat(scope.row.totalAmount).toFixed(2) }}
          </template>
        </el-table-column>
        <el-table-column prop="creationTime" label="Creation Time" />
  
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
  import axios from 'axios'
  import { ElMessage } from 'element-plus'
  
  const invoices = ref([])
  const loading = ref(false)
  const searchKeyword = ref('')
  
  const fetchSendHistory = async () => {
    loading.value = true
    try {
      const response = await axios.get('/invoice/history')
      // 只展示 status 是 PAID 或 MARKED_AS_PAID 的发票
      invoices.value = response.data.data.filter(invoice =>
        ['PAID', 'MARKED_AS_PAID'].includes(invoice.status)
      )
    } catch (err) {
      ElMessage.error('Failed to load send history')
    } finally {
      loading.value = false
    }
  }
  
  const viewInvoice = (invoice) => {
    window.location.href = `/preview?invoiceNumber=${invoice.invoiceNumber}`
  }
  
  const download = async (invoice, format) => {
    try {
      const response = await axios.post(
        '/export',
        {
          invoiceNumber: invoice.invoiceNumber,
          format
        },
        { responseType: 'blob' }
      )
  
      const blob = new Blob([response.data])
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      const filename = `invoice_${invoice.invoiceNumber}.${format}`
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      document.body.removeChild(a)
      window.URL.revokeObjectURL(url)
    } catch (err) {
      ElMessage.error(`Download ${format.toUpperCase()} failed`)
    }
  }
  
  const filteredInvoices = computed(() => {
    const keyword = searchKeyword.value.trim().toLowerCase()
    if (!keyword) return invoices.value
    return invoices.value.filter(invoice =>
      invoice.invoiceNumber?.toLowerCase().includes(keyword)
    )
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