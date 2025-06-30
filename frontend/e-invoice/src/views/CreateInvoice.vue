<template>
  <div style="background-color: #DBF4FF; padding: 40px; min-height: calc(100vh - 100px);">

    <form @submit.prevent="submitInvoice" style="display: flex; gap: 40px; justify-content: center;">
      <!-- 左侧字段 -->
      <div style="flex: 1;">
        <div v-for="(field, key) in leftFields" :key="key" style="margin-bottom: 16px;">
          <label>{{ field }}</label>
          <input 
            v-model="form[key]" 
            :type="key === 'issueDate' ? 'date' : 'text'" 
            style="width: 100%; padding: 6px;" 
            :required="requiredFields.includes(key)"
            :minlength="key === 'supplierName' || key === 'customerName' || key === 'invoiceNumber' ? 1 : undefined"
            :title="getFieldTitle(key)"
          />
        </div>
      </div>

      <!-- 右侧字段 -->
      <div style="flex: 1;">
        <div style="margin-bottom: 16px;">
          <label>Description of the goods or services</label>
          <input 
            v-model="form.description" 
            type="text" 
            style="width: 100%; padding: 6px;" 
            required
            minlength="1"
            title="Item description is required"
          />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Quantity</label>
          <input 
            v-model="form.quantity" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            required
            min="1"
            step="1"
            title="Quantity must be a positive integer"
          />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Unit Price</label>
          <input 
            v-model="form.unitPrice" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            required
            min="0"
            step="0.01"
            title="Unit price must be zero or positive"
          />
        </div>

        <!-- GST 单选框 -->
        <div style="margin-bottom: 16px;">
          <label>Whether GST is included</label>
          <div style="display: flex; gap: 10px; margin-top: 6px;">
            <label><input type="radio" value="yes" v-model="form.gstIncluded" /> Yes</label>
            <label><input type="radio" value="no" v-model="form.gstIncluded" /> No</label>
          </div>
        </div>

        <div style="margin-bottom: 16px;">
          <label>Total price per item</label>
          <input 
            v-model="form.totalPerItem" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            min="0"
            step="0.01"
            readonly
            title="Automatically calculated"
          />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Total Price</label>
          <input 
            v-model="form.totalPrice" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            min="0"
            step="0.01"
            readonly
            title="Automatically calculated"
          />
        </div>
        <div style="margin-bottom: 16px;">
          <label>GST</label>
          <input 
            v-model="form.gst" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            min="0"
            step="0.01"
            title="GST amount (optional, must be zero or positive)"
          />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Total amount payable</label>
          <input 
            v-model="form.totalPayable" 
            type="number" 
            style="width: 100%; padding: 6px;" 
            min="0"
            step="0.01"
            readonly
            title="Automatically calculated"
          />
        </div>

        <!-- Format Selection -->
        <div style="margin-bottom: 16px;">
          <label>Invoice Format</label>
          <div style="display: flex; gap: 10px; margin-top: 6px;">
            <label><input type="radio" value="pdf" v-model="selectedFormat" /> PDF</label>
            <label><input type="radio" value="xml" v-model="selectedFormat" /> XML</label>
          </div>
        </div>
      </div>
    </form>

    <!-- 按钮区 -->
    <div style="margin-top: 30px; display: flex; justify-content: space-between; max-width: 900px; margin-left: auto; margin-right: auto;">
      <button @click="goBack" style="padding: 8px 20px; background-color: #D9D9D9; font-weight: bold;">Back</button>
      <div style="display: flex; gap: 10px;">
        <button @click="validateInvoice" style="padding: 8px 20px; background-color: #FFA500; font-weight: bold; color: white;">Validate</button>
        <button @click="previewInvoice" style="padding: 8px 20px; background-color: #4CAF50; font-weight: bold; color: white;">Preview</button>
        <button @click="submitInvoice" style="padding: 8px 20px; background-color: #2196F3; font-weight: bold; color: white;">Create Invoice</button>
      </div>
    </div>

    <!-- 验证结果 -->
    <div v-if="validationResult" style="margin-top: 20px; max-width: 900px; margin-left: auto; margin-right: auto;">
      <div v-if="validationResult.valid" style="padding: 10px; background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px; color: #155724;">
        ✅ Invoice data is valid!
      </div>
      <div v-else style="padding: 10px; background-color: #f8d7da; border: 1px solid #f5c6cb; border-radius: 5px; color: #721c24;">
        ❌ Validation errors:
        <ul style="margin-top: 10px;">
          <li v-for="error in validationResult.errors" :key="error">{{ error }}</li>
        </ul>
      </div>
    </div>

    <!-- 预览结果 -->
    <div v-if="previewData" style="margin-top: 20px; max-width: 900px; margin-left: auto; margin-right: auto;">
      <div style="padding: 20px; background-color: #fff; border: 1px solid #ddd; border-radius: 5px;">
        <h3>Invoice Preview</h3>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 15px;">
          <div>
            <p><strong>Invoice Number:</strong> {{ previewData.invoice_number }}</p>
            <p><strong>Supplier:</strong> {{ previewData.supplier }}</p>
            <p><strong>Customer:</strong> {{ previewData.customer }}</p>
            <p><strong>Description:</strong> {{ previewData.description }}</p>
          </div>
          <div>
            <p><strong>Quantity:</strong> {{ previewData.quantity }}</p>
            <p><strong>Unit Price:</strong> ${{ previewData.unit_price }}</p>
            <p><strong>Subtotal:</strong> ${{ previewData.subtotal }}</p>
            <p><strong>GST:</strong> ${{ previewData.gst }}</p>
            <p style="font-size: 18px; font-weight: bold;"><strong>Total:</strong> ${{ previewData.total }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const form = ref({
  invoiceTitle: '',
  invoiceNumber: '',
  issueDate: '',
  supplierName: '',
  abn: '',
  contactInfo: '',
  customerName: '',
  customerContact: '',
  description: '',
  quantity: '',
  unitPrice: '',
  gstIncluded: '',
  totalPerItem: '',
  totalPrice: '',
  gst: '',
  totalPayable: '',
})

const selectedFormat = ref('pdf')
const validationResult = ref(null)
const previewData = ref(null)

const leftFields = {
  invoiceTitle: 'Invoice Title',
  invoiceNumber: 'Invoice Number',
  issueDate: 'Issue Date',
  supplierName: 'Supplier Name',
  abn: 'Australian Business Number',
  contactInfo: 'Contact information (such as address, email, phone number)',
  customerName: 'Customer Name',
  customerContact: 'Customer contact information',
}

// Validation rules - matching backend Pydantic validation
const requiredFields = ['invoiceNumber', 'issueDate', 'supplierName', 'customerName']

const getFieldTitle = (key) => {
  const titles = {
    invoiceNumber: 'Invoice number is required (minimum 1 character)',
    issueDate: 'Issue date is required',
    supplierName: 'Supplier name is required (minimum 1 character)',
    customerName: 'Customer name is required (minimum 1 character)',
    invoiceTitle: 'Invoice title (optional)',
    abn: 'Australian Business Number (optional)',
    contactInfo: 'Contact information (optional)',
    customerContact: 'Customer contact information (optional)'
  }
  return titles[key] || ''
}

const goBack = () => {
  router.back()
}

// Auto-calculate fields when quantity or unitPrice changes
watch([() => form.value.quantity, () => form.value.unitPrice], () => {
  const quantity = parseFloat(form.value.quantity) || 0
  const unitPrice = parseFloat(form.value.unitPrice) || 0
  const totalPerItem = quantity * unitPrice
  
  form.value.totalPerItem = totalPerItem.toFixed(2)
  form.value.totalPrice = totalPerItem.toFixed(2)
  
  // Calculate total payable (including GST if provided)
  const gst = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (totalPerItem + gst).toFixed(2)
})

// Auto-calculate total payable when GST changes
watch(() => form.value.gst, () => {
  const totalPrice = parseFloat(form.value.totalPrice) || 0
  const gst = parseFloat(form.value.gst) || 0
  form.value.totalPayable = (totalPrice + gst).toFixed(2)
})

// HTML5 form validation check
const checkFormValidity = () => {
  const formElement = document.querySelector('form')
  if (!formElement.checkValidity()) {
    formElement.reportValidity()
    return false
  }
  return true
}

const validateInvoice = async () => {
  try {
    // First check HTML5 validation
    if (!checkFormValidity()) {
      return
    }
    
    // Clear previous results
    validationResult.value = null
    previewData.value = null
    
    const response = await fetch('http://localhost:5020/invoice/validate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(form.value)
    })

    if (response.ok) {
      const result = await response.json()
      validationResult.value = result
    } else {
      const error = await response.json()
      validationResult.value = {
        valid: false,
        errors: error.errors || [error.error || 'Validation failed']
      }
    }
  } catch (error) {
    console.error('Error validating invoice:', error)
    validationResult.value = {
      valid: false,
      errors: [`Network error: ${error.message}. Please check if the backend is running on http://localhost:5020`]
    }
  }
}

const previewInvoice = async () => {
  try {
    // First check HTML5 validation
    if (!checkFormValidity()) {
      return
    }
    
    // Clear previous results
    validationResult.value = null
    previewData.value = null
    
    const response = await fetch('http://localhost:5020/invoice/preview', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(form.value)
    })

    if (response.ok) {
      const result = await response.json()
      previewData.value = result.preview
    } else {
      const error = await response.json()
      const errorMessage = error.errors ? error.errors.join(', ') : (error.error || 'Preview failed')
      alert(`Preview Error: ${errorMessage}`)
    }
  } catch (error) {
    console.error('Error previewing invoice:', error)
    alert(`Network error: ${error.message}. Please check if the backend is running.`)
  }
}

const submitInvoice = async () => {
  try {
    // First check HTML5 validation
    if (!checkFormValidity()) {
      return
    }
    
    // Clear previous results
    validationResult.value = null
    previewData.value = null
    
    const response = await fetch('http://localhost:5020/invoice/generate', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        ...form.value,
        format: selectedFormat.value
      })
    })

    if (response.ok) {
      const blob = await response.blob()
      const filename = response.headers.get('Content-Disposition')?.split('filename=')[1] || 'invoice.pdf'
      
      // Download file
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename.replace(/"/g, '')
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      alert('Invoice generated successfully!')
    } else {
      const error = await response.json()
      const errorMessage = error.errors ? error.errors.join(', ') : (error.error || 'Generation failed')
      alert(`Error: ${errorMessage}`)
    }
  } catch (error) {
    console.error('Error generating invoice:', error)
    alert(`Network error: ${error.message}. Please check if the backend is running.`)
  }
}
</script>
