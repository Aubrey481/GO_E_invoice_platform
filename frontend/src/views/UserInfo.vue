<template>
  <div class="user-info-page">
    <!--  Page title -->
    <h2 class="title">User Information</h2>

    <!--  User info card -->
    <el-card class="info-card" shadow="hover">
      <el-form :model="form" label-width="120px" class="info-form">
        <!-- Email (read-only) -->
        <el-form-item label="Email">
          <el-input v-model="form.email" disabled />
        </el-form-item>

        <!-- Username (read-only) -->
        <el-form-item label="Username">
          <el-input v-model="form.username" disabled />
        </el-form-item>

        <!-- Action buttons -->
        <el-form-item class="button-group">
          <div class="button-wrapper">
            <!--  Change password button -->
            <el-button type="warning" @click="showPasswordDialog">
              Modify Password
            </el-button>
            <!--  Change notification email button -->
            <el-button type="primary" @click="showEmailDialog">
              Modify Notification Email
            </el-button>
          </div>
        </el-form-item>
      </el-form>
    </el-card>

    <!--  Change password dialog -->
    <el-dialog
      v-model="passwordDialogVisible"
      title="Change Password"
      width="400px"
      :before-close="handlePasswordDialogClose"
    >
      <el-form
        :model="passwordForm"
        :rules="passwordRules"
        ref="passwordFormRef"
        label-width="120px"
      >
        <!-- Current password -->
        <el-form-item label="Current Password" prop="currentPassword">
          <el-input
            v-model="passwordForm.currentPassword"
            type="password"
            show-password
            placeholder="Enter current password"
          />
        </el-form-item>

        <!--  New password -->
        <el-form-item label="New Password" prop="newPassword">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            show-password
            placeholder="Enter new password"
          />
        </el-form-item>

        <!-- Confirm new password -->
        <el-form-item label="Confirm Password" prop="confirmPassword">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            show-password
            placeholder="Confirm new password"
          />
        </el-form-item>
        <!--  Dialog footer buttons -->
        <el-form-item>
          <el-button @click="cancelPasswordChange">Cancel</el-button>
          <el-button type="primary" @click="changePassword" :loading="isChangingPassword">Confirm</el-button>
        </el-form-item>
      </el-form>
    </el-dialog>

    <!-- Change email dialog -->
    <el-dialog
      v-model="emailDialogVisible"
      title="Change Email"
      width="500px"
      :before-close="handleEmailDialogClose"
    >
      <el-form
        :model="emailForm"
        :rules="emailRules"
        ref="emailFormRef"
        label-width="120px"
      >
        <!-- Current notification email -->
        <el-form-item>
          <span style="font-size: 14px; color: #606266;">
            Current notification email: <strong>{{ form.email }}</strong>
          </span>
        </el-form-item>

        <!-- New email input -->
        <el-form-item label="New Email" prop="notification_email">
          <el-input
            v-model="emailForm.notification_email"
            placeholder="Enter a new email for refresh notifications"
          />
        </el-form-item>

        <!-- Hint text -->
        <el-form-item>
          <div style="font-size: 13px; color: #e90d27; margin-top: -10px;">
            * The new email is only used for receiving invoice refresh notifications, NOT for login.
          </div>
        </el-form-item>

        <!-- Dialog footer buttons -->
        <el-form-item>
          <el-button @click="cancelEmailChange">Cancel</el-button>
          <el-button type="primary" @click="changeEmail" :loading="isChangingEmail">Confirm</el-button>
        </el-form-item>
      </el-form>
    </el-dialog>
  </div>
</template>

<script setup>

import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// User info form data
const form = reactive({
  email: '',
  username: ''
})

/* =====  Change password logic ===== */
const passwordDialogVisible = ref(false)
const passwordFormRef = ref(null)
const isChangingPassword = ref(false)
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

//  Password form validation rules
const passwordRules = {
  currentPassword: [
    { required: true, message: 'Please enter the current password', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: 'Please enter the new password', trigger: 'blur' },
    { min: 6, message: 'New password must be at least 6 characters', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: 'Please confirm the new password', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('Passwords do not match'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const showPasswordDialog = () => {
  passwordDialogVisible.value = true
  resetPasswordForm()
}

const cancelPasswordChange = () => {
  passwordDialogVisible.value = false
  resetPasswordForm()
}

const handlePasswordDialogClose = () => {
  ElMessageBox.confirm(
    'Are you sure you want to close the password modification window?',
    'Confirm',
    {
      confirmButtonText: 'Yes',
      cancelButtonText: 'No',
      type: 'warning'
    }
  ).then(() => {
    passwordDialogVisible.value = false
    resetPasswordForm()
  }).catch(() => {})
}

const resetPasswordForm = () => {
  passwordForm.currentPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmPassword = ''
  if (passwordFormRef.value) passwordFormRef.value.clearValidate()
}

const changePassword = async () => {
  if (!passwordFormRef.value) return
  try {
    await passwordFormRef.value.validate()
    isChangingPassword.value = true
    const res = await fetch('http://localhost:5020/change-password', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
      },
      body: JSON.stringify({
        currentPassword: passwordForm.currentPassword,
        newPassword: passwordForm.newPassword,
        confirmPassword: passwordForm.confirmPassword
      })
    })
    const data = await res.json()
    if (res.ok) {
      ElMessage.success(data.message || 'Password updated successfully!')
      passwordDialogVisible.value = false
      resetPasswordForm()
    } else {
      ElMessage.error(data.error || data.message || 'Password update failed')
    }
  } catch (error) {
    ElMessage.error('Password update failed: ' + error.message)
  } finally {
    isChangingPassword.value = false
  }
}
// Modify the email section
const emailDialogVisible = ref(false)
const emailFormRef = ref(null)
const isChangingEmail = ref(false)

const emailForm = reactive({
  notification_email: ''
})
//  Email form validation rules
const emailRules = {
  notification_email: [
    { required: true, message: 'Please enter a new email', trigger: 'blur' },
    {
      type: 'email',
      message: 'Please enter a valid email address',
      trigger: 'blur'
    }
  ]
}
 // Show email dialog
 const showEmailDialog = () => {
  emailDialogVisible.value = true
  resetEmailForm()
}
//  Cancel change email
const cancelEmailChange = () => {
  emailDialogVisible.value = false
  resetEmailForm()
}
// Confirm before close
const handleEmailDialogClose = () => {
  ElMessageBox.confirm(
    'Are you sure you want to close the email modification window?',
    'Confirm',
    {
      confirmButtonText: 'Yes',
      cancelButtonText: 'No',
      type: 'warning'
    }
  ).then(() => {
    emailDialogVisible.value = false
    resetEmailForm()
  }).catch(() => {})
}
 //  Reset email form
 const resetEmailForm = () => {
  emailForm.notification_email = ''
  if (emailFormRef.value) emailFormRef.value.clearValidate()
}

// Submit email change
const changeEmail = async () => {
  if (!emailFormRef.value) return
  try {
    await emailFormRef.value.validate()
    isChangingEmail.value = true
    const res = await fetch('http://localhost:5020/notification-email', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
      },
      body: JSON.stringify({
        notification_email: emailForm.notification_email
      })
    })
    const data = await res.json()
    if (res.ok && data.success) {
      ElMessage.success(data.message || 'Email updated successfully!')
      emailDialogVisible.value = false
      resetEmailForm()
    } else {
      ElMessage.error(data.error || data.message || 'Email update failed')
    }
  } catch (error) {
    ElMessage.error('Email update failed: ' + error.message)
  } finally {
    isChangingEmail.value = false
  }
}

// Load user info on mount
onMounted(() => {
  const userStr = localStorage.getItem('userInfo')
  if (userStr) {
    try {
      const user = JSON.parse(userStr)
      form.email = user.email || ''
      form.username = user.username || ''
    } catch (parseError) {
      console.error('Failed to parse user info:', parseError)
      ElMessage.error('Failed to load user information')
    }
  } else {
    ElMessage.error('Not logged in')
  }
})
</script>

<style scoped>
.user-info-page {
  max-width: 500px;
  margin: 50px auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.info-card {
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.title {
  color: #333;
  margin-bottom: 20px;
  text-align: center;
}

.button-group {
  justify-content: center;
}

.button-wrapper {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.button-wrapper .el-button {
  min-width: 140px;
  height: 40px;
  font-size: 14px;
}

</style>
