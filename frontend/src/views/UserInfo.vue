<template>
  <div class="user-info-page">
    <h2 class="title">User Information</h2>

    <el-card class="info-card" shadow="hover">
      <el-form :model="form" label-width="120px" class="info-form">
        <el-form-item label="Email">
          <el-input v-model="form.email" disabled />
        </el-form-item>

        <el-form-item label="Username">
          <el-input v-model="form.username" disabled />
        </el-form-item>

        <el-form-item>
          <el-button type="warning" @click="showPasswordDialog">Modify Password</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 修改密码弹窗 -->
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
        <el-form-item label="Current Password" prop="currentPassword">
          <el-input
            v-model="passwordForm.currentPassword"
            type="password"
            show-password
            placeholder="Enter current password"
          />
        </el-form-item>

        <el-form-item label="New Password" prop="newPassword">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            show-password
            placeholder="Enter new password"
          />
        </el-form-item>

        <el-form-item label="Confirm Password" prop="confirmPassword">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            show-password
            placeholder="Confirm new password"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="cancelPasswordChange">Cancel</el-button>
          <el-button type="primary" @click="confirmPasswordChange" :loading="isChangingPassword">Confirm</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// 表单数据
const form = reactive({
  email: '',
  username: ''
})

// 密码修改相关
const passwordDialogVisible = ref(false)
const passwordFormRef = ref(null)
const isChangingPassword = ref(false)
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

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

// 弹窗控制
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

// 使用 signup 接口修改密码
const confirmPasswordChange = async () => {
  if (!passwordFormRef.value) return
  
  try {
    await passwordFormRef.value.validate()
    isChangingPassword.value = true

    // 1. 先验证当前密码
    const loginRes = await fetch('http://localhost:5020/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        email: form.email,
        password: passwordForm.currentPassword
      })
    })

    const loginData = await loginRes.json()
    if (!loginRes.ok || !loginData.user_id) {
      ElMessage.error('Current password is incorrect')
      return
    }

    // 2. 使用 signup 接口更新密码
    const signupRes = await fetch('http://localhost:5020/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        email: form.email,
        username: form.username,
        password: passwordForm.newPassword,
        confirm_password: passwordForm.confirmPassword,
        update_existing: true  // 添加标识表明这是更新操作
      })
    })

    if (signupRes.ok) {
      ElMessage.success('Password updated successfully!')
      passwordDialogVisible.value = false
      resetPasswordForm()
    } else {
      const signupData = await signupRes.json()
      throw new Error(signupData.error || signupData.message || 'Password update failed')
    }

  } catch (error) {
    console.error('Password change error:', error)
    ElMessage.error('Password update failed: ' + error.message)
  } finally {
    isChangingPassword.value = false
  }
}

// 页面加载时从 localStorage 加载用户信息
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
</style>