<template>
  <div style="background-color: #DBF4FF; padding: 10px 40px 40px; min-height: calc(100vh - 100px);">
    <!-- 添加卡片容器 -->
    <el-card shadow="hover" style="max-width: 1200px; margin: auto; padding: 40px; border-radius: 12px;">
    <!-- 添加标题 -->
    <h2 class="card-title">Create Your Invoice Here</h2>
      <form @submit.prevent="handleSubmit" style="display: flex; gap: 40px; justify-content: center;">
        <!-- 左侧字段 -->
        <div style="flex: 1;">
          <div v-for="(label, key) in leftFields" :key="key" style="margin-bottom: 16px;">
            <label>{{ label }}</label>
            <el-date-picker
              v-if="key === 'issueDate'"
              v-model="form[key]"
              type="date"
              placeholder="Select date"
              format="YYYY/MM/DD"
              value-format="YYYY-MM-DD"
              :required="requiredFields.includes(key)"
              class="custom-input-style"
              style="width: 100%;"
            />
            <input
              v-else
              v-model="form[key]"
              :type="key.includes('Email') ? 'email' : 'text'"
              :required="requiredFields.includes(key)"
              style="width: 100%; padding: 6px;"
              :title="getFieldTitle(key)"
            />
          </div>
        </div>

        <!-- 右侧字段 -->
        <div style="flex: 1;">
          <div style="margin-bottom: 16px;">
            <label>Description</label>
            <input v-model="form.description" type="text" required style="width: 100%; padding: 6px;" title="Item description is required" />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Quantity</label>
            <input v-model="form.quantity" type="number" required min="1" step="1" style="width: 100%; padding: 6px;" title="Quantity must be a positive integer" />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Unit Price</label>
            <input v-model="form.unitPrice" type="number" required min="0" step="0.01" style="width: 100%; padding: 6px;" title="Unit price must be zero or positive" />
          </div>
          <div style="margin-bottom: 16px;">
            <label>GST (%)</label>
            <input v-model="form.gst" type="number" required min="0" step="0.01" style="width: 100%; padding: 6px;" title="Enter percentage (e.g., 10 for 10%). Backend multiplies it by 0.01 * total." />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Total price per item</label>
            <input v-model="form.totalPerItem" type="number" style="width: 100%; padding: 6px;" readonly title="Automatically calculated" />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Total Price</label>
            <input v-model="form.totalPrice" type="number" style="width: 100%; padding: 6px;" readonly title="Automatically calculated" />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Total amount payable</label>
            <input v-model="form.totalPayable" type="number" style="width: 100%; padding: 6px;" readonly title="Automatically calculated" />
          </div>
        </div>
      </form>

      <!-- 按钮样式 -->
      <div style="display: flex; justify-content: center; gap: 20px; margin-top: 30px;">
        <el-button @click="handleBack" type="info" plain>Back</el-button>
        <el-button @click="handleReset" type="danger">Reset</el-button>
        <el-button @click="handleSubmit" type="success">Create</el-button>
      </div>
    </el-card>
  </div>
</template>


<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()

const initialForm = {
  invoiceNumber: '',
  invoiceNote: '',
  terms: '',
  supplierGivenName: '',
  supplierSurname: '',
  supplierEmail: '',
  customerGivenName: '',
  customerSurname: '',
  customerEmail: '',
  issueDate: '',
  description: '',
  quantity: '',
  unitPrice: '',
  gst: '',
  totalPerItem: '',
  totalPrice: '',
  totalPayable: '',
}

const form = ref({ ...initialForm })

const requiredFields = [
  'supplierGivenName', 'supplierSurname', 'supplierEmail',
  'customerGivenName', 'customerSurname', 'customerEmail',
  'issueDate', 'description', 'quantity', 'unitPrice', 'gst'
]

const leftFields = {
  invoiceNote: 'Invoice Note',
  invoiceNumber: 'Invoice Number',
  terms: 'Terms',
  supplierGivenName: 'Supplier Given Name',
  supplierSurname: 'Supplier Surname',
  supplierEmail: 'Supplier Email',
  customerGivenName: 'Customer Given Name',
  customerSurname: 'Customer Surname',
  customerEmail: 'Customer Email',
  issueDate: 'Issue Date',
}

const getFieldTitle = (key) => {
  const map = {
    supplierEmail: 'Required, must be valid email',
    customerEmail: 'Required, must be valid email',
    issueDate: 'Required',
    invoiceNote: 'Optional',
    invoiceNumber: 'Optional',
    terms: 'Optional'
  }
  return map[key] || 'Required'
}

watch([() => form.value.quantity, () => form.value.unitPrice], () => {
  const q = parseFloat(form.value.quantity) || 0
  const u = parseFloat(form.value.unitPrice) || 0
  const subtotal = q * u
  form.value.totalPerItem = subtotal.toFixed(2)
  form.value.totalPrice = subtotal.toFixed(2)
  const gstRate = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (subtotal * (1 + gstRate * 0.01)).toFixed(2)
})

watch(() => form.value.gst, () => {
  const totalPrice = parseFloat(form.value.totalPrice) || 0
  const gstRate = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (totalPrice * (1 + gstRate * 0.01)).toFixed(2)
})

const handleReset = () => {
  form.value = { ...initialForm }
  ElMessage.success('Form has been reset.')
}

const handleBack = () => {
  router.push('/manager/home')
}

const handleSubmit = async () => {
  try {
    const res = await fetch('http://localhost:5020/invoice/validate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value),
      credentials: 'include'
    })

    const validation = await res.json()
    if (!validation.valid) {
      ElMessage.error('Validation failed: ' + validation.errors.join(', '))
      return
    }

    const token = localStorage.getItem('access_token')
    const gen = await fetch('http://localhost:5020/invoice/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(form.value)
    })

    const result = await gen.json()
    if (gen.ok && result.success) {
      ElMessage.success('Invoice created successfully!')
      router.push('/manager/my')
    } else {
      ElMessage.error('Invoice creation failed: ' + (result.error || 'Unknown error'))
    }
  } catch (err) {
    ElMessage.error('Network error: ' + err.message)
  }
}
</script>

<style scoped>
.card-title {
  text-align: center;
  font-size: 24px;
  font-weight: 700;
  margin: 10px 0 20px; 
  color: #333;
  font-family: "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
}

.custom-input-style :deep(.el-input__wrapper) {
  border: 1px solid black !important;
  border-radius: 4px !important;
  box-shadow: none !important;
  background-color: white !important;
  padding: 0 !important;
  height: 32px !important;
  display: flex !important;
  align-items: center !important;
}

.custom-input-style :deep(.el-input__inner) {
  font-size: 14px !important;
  padding: 6px !important;
  font-family: inherit !important;
  background-color: transparent !important;
  height: 100% !important;
  border: none !important;
  box-shadow: none !important;
}
</style>