<template>
  <!--  Page container -->
  <div style="background-color: #DBF4FF; padding: 10px 40px 40px; min-height: calc(100vh - 100px);">
    <!-- Invoice form card -->
    <el-card shadow="hover" style="max-width: 1200px; margin: auto; padding: 40px; border-radius: 12px;">
      <h2 class="card-title">Create Your Invoice Here</h2>
      <!-- Invoice creation form -->
      <form @submit.prevent="handleSubmit" style="display: flex; gap: 40px; justify-content: center;">
                <!--  Left column fields -->
        <div style="flex: 1;">
          <div v-for="(label, key) in leftFields" :key="key" style="margin-bottom: 16px;">
            <label>{{ label }}</label>
            <!-- Date picker -->
            <el-date-picker
              v-if="key === 'issueDate'"
              v-model="form[key]"
              type="date"
              placeholder="Select date"
              format="YYYY/MM/DD"
              value-format="YYYY-MM-DD"
              :class="['custom-input-style', { 'invalid-field': showValidation && !form[key] }]"
              style="width: 100%;"
            />
            <!--  Standard input -->
            <div v-else style="position: relative;">
              <input
                :ref="key === 'invoiceNumber' ? invoiceNumberRef : null"
                v-model="form[key]"
                :type="key.includes('Email') ? 'email' : 'text'"
                style="width: 100%; padding: 6px;"
                :title="getFieldTitle(key)"
                :class="{
                  'invalid-field': showValidation && !form[key],
                  'invoice-duplicate': key === 'invoiceNumber' && invoiceNumberDuplicate
                }"
              />
              <!--  Duplicate invoice number icon -->
              <el-icon
                v-if="key === 'invoiceNumber' && invoiceNumberDuplicate"
                style="position: absolute; right: 8px; top: 6px; color: red;"
              >
                <CircleClose />
              </el-icon>
            </div>
          </div>
        </div>

        <!--  Right column fields -->
        <div style="flex: 1;">
          <!--  Description -->
          <div style="margin-bottom: 16px;">
            <label>Description</label>
            <input
              v-model="form.description"
              type="text"
              style="width: 100%; padding: 6px;"
              title="Item description is required"
              :class="{ 'invalid-field': showValidation && !form.description }"
            />
          </div>
          <!--  Quantity -->
          <div style="margin-bottom: 16px;">
            <label>Quantity</label>
            <input
              v-model="form.quantity"
              type="number"
              min="1"
              step="1"
              style="width: 100%; padding: 6px;"
              title="Quantity must be a positive integer"
              :class="{ 'invalid-field': showValidation && !form.quantity }"
            />
          </div>
          <!-- Unit Price -->
          <div style="margin-bottom: 16px;">
            <label>Unit Price</label>
            <input
              v-model="form.unitPrice"
              type="number"
              min="0"
              step="0.01"
              style="width: 100%; padding: 6px;"
              title="Unit price must be zero or positive"
              :class="{ 'invalid-field': showValidation && !form.unitPrice }"
            />
          </div>
          <!--  GST  -->
          <div style="margin-bottom: 16px;">
            <label>GST (%)</label>
            <input
              v-model="form.gst"
              type="number"
              min="0"
              step="0.01"
              style="width: 100%; padding: 6px;"
              title="Enter percentage (e.g., 10 for 10%)"
              :class="{ 'invalid-field': showValidation && !form.gst }"
            />
          </div>
          <!--  Auto-calculated fields -->
          <div style="margin-bottom: 16px;">
            <label>Total price per item</label>
            <input v-model="form.totalPerItem" type="number" style="width: 100%; padding: 6px;" readonly />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Total Price</label>
            <input v-model="form.totalPrice" type="number" style="width: 100%; padding: 6px;" readonly />
          </div>
          <div style="margin-bottom: 16px;">
            <label>Total amount payable</label>
            <input v-model="form.totalPayable" type="number" style="width: 100%; padding: 6px;" readonly />
          </div>
        </div>
      </form>

      <!--  Action buttons -->
      <div style="display: flex; justify-content: center; gap: 20px; margin-top: 30px;">
        <el-button @click="handleBack" type="info" plain>Back</el-button>
        <el-button @click="handleReset" type="danger">Reset</el-button>
        <el-button @click="handleSubmit" type="success">Create</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
//  Import dependencies
import { ref, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { CircleClose } from '@element-plus/icons-vue'

const router = useRouter()
// Ref for invoice number input
const invoiceNumberRef = ref(null)
const invoiceNumberDuplicate = ref(false)

//  Initial form state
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
const showValidation = ref(false)

// Required fields list
const requiredFields = [
  'supplierGivenName', 'supplierSurname', 'supplierEmail',
  'customerGivenName', 'customerSurname', 'customerEmail',
  'issueDate', 'description', 'quantity', 'unitPrice', 'gst'
]

// Left column field labels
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

//  Get field title tooltip
const getFieldTitle = (key) => {
  const map = {
    supplierEmail: 'Required',
    customerEmail: 'Required',
    issueDate: 'Required',
    invoiceNote: 'Optional',
    invoiceNumber: 'Optional',
    terms: 'Optional'
  }
  return map[key] || 'Required'
}

//  Form validation
const validateForm = () => {
  showValidation.value = true
  for (const key of requiredFields) {
    const value = form.value[key]
    if (!value || value.toString().trim() === '') {
      const fieldLabel = leftFields[key] || key
      ElMessage.error(`${fieldLabel} cannot be empty`)
      return false
    }
  }
  return true
}

//  Auto-calc total when quantity or unit price changes
watch([() => form.value.quantity, () => form.value.unitPrice], () => {
  const q = parseFloat(form.value.quantity) || 0
  const u = parseFloat(form.value.unitPrice) || 0
  const subtotal = q * u
  form.value.totalPerItem = subtotal.toFixed(2)
  form.value.totalPrice = subtotal.toFixed(2)
  const gstRate = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (subtotal * (1 + gstRate * 0.01)).toFixed(2)
})

// Auto-calc payable total when GST changes
watch(() => form.value.gst, () => {
  const totalPrice = parseFloat(form.value.totalPrice) || 0
  const gstRate = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (totalPrice * (1 + gstRate * 0.01)).toFixed(2)
})

//Reset form
const handleReset = () => {
  form.value = { ...initialForm }
  showValidation.value = false
  invoiceNumberDuplicate.value = false
  ElMessage.success('Form has been reset.')
}

// Navigate back
const handleBack = () => {
  router.push('/manager/home')
}

//  Submit form
const handleSubmit = async () => {
  if (!validateForm()) return

  invoiceNumberDuplicate.value = false

  try {
    // Step 1: Backend validation
    const res = await fetch('http://localhost:5020/invoice/validate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value),
      credentials: 'include'
    })

    const validation = await res.json()
    if (!validation.valid) {
      const errorMessages = validation.errors || []
      const hasDuplicateError = errorMessages.some(e => 
        typeof e === 'string' && (
          e.toLowerCase().includes('invoice number already exists') ||
          e.toLowerCase().includes('duplicate invoice number') ||
          e.includes('DUPLICATE_INVOICE_NUMBER')
        )
      )
      // Duplicate invoice handling
      if (hasDuplicateError) {
        ElMessage.error('This invoice number already exists. Please use a different invoice number.')
        form.value.invoiceNumber = ''
        invoiceNumberDuplicate.value = true
        await nextTick()
        invoiceNumberRef.value?.focus()
      } else {
        // Show the specific backend error message
        const firstError = errorMessages[0] || 'Validation failed'
        ElMessage.error(firstError)
      }
      return
    }

    // Step 2: Generate invoice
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

    // Handle token expiration
    if (gen.status === 401 || (result?.error?.toLowerCase()?.includes('token'))) {
      ElMessage.error('Login expired. Please login again.')
      router.push('/login')
      return
    }

    //Success
    if (gen.ok && result.success) {
      ElMessage.success('Invoice created successfully!')
      router.push('/manager/my')
    } else {
      // Show the specific error message from backend
      const errorMessage = result.error || result.message || 'Invoice creation failed. Please check your input and try again.'
      
      // Check for duplicate invoice number error
      if (errorMessage.toLowerCase().includes('invoice number already exists') || 
          errorMessage.toLowerCase().includes('duplicate invoice number') ||
          errorMessage.includes('DUPLICATE_INVOICE_NUMBER')) {
        ElMessage.error('This invoice number already exists. Please use a different invoice number.')
        form.value.invoiceNumber = ''
        invoiceNumberDuplicate.value = true
        await nextTick()
        invoiceNumberRef.value?.focus()
      } else {
        ElMessage.error(errorMessage)
      }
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

.invalid-field {
  border: 1px solid red !important;
  background-color: #ffecec !important;
  border-radius: 4px;
}

.invoice-duplicate {
  border: 1px solid red !important;
  background-color: #ffecec !important;
  border-radius: 4px;
}
</style>