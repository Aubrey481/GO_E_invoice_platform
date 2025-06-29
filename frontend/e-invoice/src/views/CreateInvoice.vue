<template>
  <div style="background-color: #DBF4FF; padding: 40px; min-height: calc(100vh - 100px);">

    <form @submit.prevent="submitInvoice" style="display: flex; gap: 40px; justify-content: center;">
      <!-- 左侧字段 -->
      <div style="flex: 1;">
        <div v-for="(field, key) in leftFields" :key="key" style="margin-bottom: 16px;">
          <label>{{ field }}</label>
          <input v-model="form[key]" type="text" style="width: 100%; padding: 6px;" />
        </div>
      </div>

      <!-- 右侧字段 -->
      <div style="flex: 1;">
        <div style="margin-bottom: 16px;">
          <label>Description of the goods or services</label>
          <input v-model="form.description" type="text" style="width: 100%; padding: 6px;" />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Quantity</label>
          <input v-model="form.quantity" type="text" style="width: 100%; padding: 6px;" />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Unit Price</label>
          <input v-model="form.unitPrice" type="text" style="width: 100%; padding: 6px;" />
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
          <input v-model="form.totalPerItem" type="text" style="width: 100%; padding: 6px;" />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Total Price</label>
          <input v-model="form.totalPrice" type="text" style="width: 100%; padding: 6px;" />
        </div>
        <div style="margin-bottom: 16px;">
          <label>GST</label>
          <input v-model="form.gst" type="text" style="width: 100%; padding: 6px;" />
        </div>
        <div style="margin-bottom: 16px;">
          <label>Total amount payable</label>
          <input v-model="form.totalPayable" type="text" style="width: 100%; padding: 6px;" />
        </div>
      </div>
    </form>

    <!-- 按钮区 -->
    <div style="margin-top: 30px; display: flex; justify-content: space-between; max-width: 900px; margin-left: auto; margin-right: auto;">
      <button @click="goBack" style="padding: 8px 20px; background-color: #D9D9D9; font-weight: bold;">Back</button>
      <button @click="submitInvoice" style="padding: 8px 20px; background-color: #D9D9D9; font-weight: bold;">Create an invoice</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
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

const goBack = () => {
  router.back()
}

const submitInvoice = () => {
  console.log('Submitted invoice:', form.value)
  alert('Invoice submitted! (Functionality placeholder)')
}
</script>
