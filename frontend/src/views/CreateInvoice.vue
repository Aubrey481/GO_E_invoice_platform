<template>
  <div style="background-color: #DBF4FF; padding: 10px 40px 40px; min-height: calc(100vh - 100px);">
    <el-card shadow="hover" style="max-width: 1200px; margin: auto; padding: 40px; border-radius: 12px;">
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
              :class="['custom-input-style', { 'invalid-field': showValidation && !form[key] }]"
              style="width: 100%;"
            />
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
              <el-icon
                v-if="key === 'invoiceNumber' && invoiceNumberDuplicate"
                style="position: absolute; right: 8px; top: 6px; color: red;"
              >
                <CircleClose />
              </el-icon>
            </div>
          </div>
        </div>

        <!-- 右侧字段 -->
        <div style="flex: 1;">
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

      <div style="display: flex; justify-content: center; gap: 20px; margin-top: 30px;">
        <el-button @click="handleBack" type="info" plain>Back</el-button>
        <el-button @click="handleReset" type="danger">Reset</el-button>
        <el-button @click="handleSubmit" type="success">Create</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { CircleClose } from '@element-plus/icons-vue'

const router = useRouter()
const invoiceNumberRef = ref(null)
const invoiceNumberDuplicate = ref(false)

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
    supplierEmail: 'Required',
    customerEmail: 'Required',
    issueDate: 'Required',
    invoiceNote: 'Optional',
    invoiceNumber: 'Optional',
    terms: 'Optional'
  }
  return map[key] || 'Required'
}

const validateForm = () => {
  const errors = []
  
  // Check invoice number first
  if (!form.value.invoiceNumber?.trim()) {
    errors.push('Invoice number cannot be empty.')
  }
  
  if (!form.value.supplierGivenName?.trim()) {
    errors.push('Supplier first name is required')
  }
  if (!form.value.supplierSurname?.trim()) {
    errors.push('Supplier last name is required')
  }
  if (!form.value.customerGivenName?.trim()) {
    errors.push('Customer first name is required')
  }
  if (!form.value.customerSurname?.trim()) {
    errors.push('Customer last name is required')
  }
  if (!form.value.supplierEmail?.trim()) {
    errors.push('Supplier email is required')
  }
  if (!form.value.customerEmail?.trim()) {
    errors.push('Customer email is required')
  }
  if (!form.value.description?.trim()) {
    errors.push('Item description is required')
  }
  if (!form.value.quantity || form.value.quantity <= 0) {
    errors.push('Quantity must be greater than 0')
  }
  if (!form.value.unitPrice || form.value.unitPrice <= 0) {
    errors.push('Unit price must be greater than 0')
  }
  
  return errors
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
  showValidation.value = false
  invoiceNumberDuplicate.value = false
  ElMessage.success('Form has been reset.')
}

const handleBack = () => {
  router.push('/manager/home')
}

const handleSubmit = async () => {
  const errors = validateForm()
  if (errors.length > 0) {
    ElMessage.error(errors[0]) // Show first error
    return
  }

  invoiceNumberDuplicate.value = false

  try {
    const res = await fetch('http://localhost:5020/invoice/validate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form.value),
      credentials: 'include'
    })

    const validation = await res.json()
    if (!validation.valid) {
      // Check specifically for duplicate invoice number error
      const errorMessages = validation.errors || []
      const hasDuplicateError = errorMessages.some(e => 
        typeof e === 'string' && (
          e.toLowerCase().includes('invoice number already exists') ||
          e.toLowerCase().includes('duplicate invoice number') ||
          e.includes('DUPLICATE_INVOICE_NUMBER')
        )
      )
      
      if (hasDuplicateError) {
        ElMessage.error('This invoice number already exists. Please use a different invoice number.')
        form.value.invoiceNumber = ''
        invoiceNumberDuplicate.value = true
        await nextTick()
        invoiceNumberRef.value?.focus()
      } else {
        // Show other validation errors
        ElMessage.error('Validation failed: ' + errorMessages.join(', '))
      }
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

    if (gen.status === 401 || (result?.error?.toLowerCase()?.includes('token'))) {
      ElMessage.error('Login expired. Please login again.')
      router.push('/login')
      return
    }

    if (gen.ok && result.success) {
      ElMessage.success('Invoice created successfully!')
      router.push('/manager/my')
    } else {
      // First check if there's a details array with duplicate error
      const duplicateError = result?.details?.some(d => d.issue === 'DUPLICATE_INVOICE_NUMBER')
      
      if (duplicateError) {
        ElMessage.error('Invoice number already exists. Please use a different invoice number.')
        form.value.invoiceNumber = ''
        invoiceNumberDuplicate.value = true
        await nextTick()
        invoiceNumberRef.value?.focus()
      } else if (result?.details?.length > 0) {
        // Handle other detailed errors
        ElMessage.error(result.details.map(d => d.description).join(', '))
      } else if (result.error) {
        // Parse the error string to check for PayPal API errors
        const errorStr = typeof result.error === 'string' ? result.error : JSON.stringify(result.error)
        
        // Check if the error contains PayPal's duplicate invoice number error
        if (errorStr.includes('DUPLICATE_INVOICE_NUMBER') || 
            errorStr.includes('Invoice number is duplicate') ||
            errorStr.includes('"field":"/detail/invoice_number"') ||
            errorStr.includes('invoice_number') && errorStr.includes('duplicate')) {
          ElMessage.error('This invoice number already exists in the system. Please use a different invoice number.')
          form.value.invoiceNumber = ''
          invoiceNumberDuplicate.value = true
          await nextTick()
          invoiceNumberRef.value?.focus()
        } else {
          // Check for specific field-level errors
          if (errorStr.includes('Invoice Number') || errorStr.includes('invoice number')) {
            ElMessage.error('Invoice number is required. Please enter a valid invoice number.')
          } else if (errorStr.includes('Supplier Email') || errorStr.includes('INVALID_EMAIL_ADDRESS')) {
            ElMessage.error('Invalid supplier email format. Please check the email address.')
          } else if (errorStr.includes('Customer Email') || errorStr.includes('INVALID_EMAIL_ADDRESS')) {
            ElMessage.error('Invalid customer email format. Please check the email address.')
          } else if (errorStr.includes('Supplier First Name') || errorStr.includes('Supplier Last Name')) {
            ElMessage.error('Supplier name is required. Please fill in both first and last name.')
          } else if (errorStr.includes('Customer First Name') || errorStr.includes('Customer Last Name')) {
            ElMessage.error('Customer name is required. Please fill in both first and last name.')
          } else if (errorStr.includes('Item Description') || errorStr.includes('Item Quantity') || errorStr.includes('Item Unit Price')) {
            ElMessage.error('Item information is incomplete. Please check description, quantity, and unit price.')
          } else if (errorStr.includes('Invoice Date')) {
            ElMessage.error('Invoice date is required. Please select a valid date.')
          } else if (errorStr.includes('Currency')) {
            ElMessage.error('Invalid currency code. Please check the currency setting.')
          } else {
            // Try to extract a meaningful message from the error
            try {
              // If error contains PayPal error structure, try to parse it
              if (errorStr.includes('"message":')) {
                const messageMatch = errorStr.match(/"message":\s*"([^"]+)"/)
                if (messageMatch && messageMatch[1]) {
                  ElMessage.error('Invoice creation failed: ' + messageMatch[1])
                } else {
                  ElMessage.error('Invoice creation failed. Please check your input and try again.')
                }
              } else {
                ElMessage.error('Invoice creation failed. Please check your input and try again.')
              }
            } catch (e) {
              ElMessage.error('Invoice creation failed. Please check your input and try again.')
            }
          }
        }
      } else {
        // Fallback error message
        ElMessage.error('Invoice creation failed: ' + (result.message || 'Unknown error. Please try again.'))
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