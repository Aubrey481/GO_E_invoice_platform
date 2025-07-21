<template>
  <div class="user-info-page">
    <h2 class="title">User Information</h2>

    <el-card class="info-card" shadow="hover">

      <!-- 用户信息表单 -->
      <el-form :model="form" label-width="120px" class="info-form">
        <el-form-item label="Email">
          <el-input v-model="form.email" disabled />
        </el-form-item>

        <el-form-item label="Username">
          <el-input v-model="form.fullName" disabled />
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
        label-width="100px"
      >
        <el-form-item label="Current Password" prop="currentPassword">
          <el-input
            v-model="passwordForm.currentPassword"
            type="password"
            show-password
            placeholder="Please enter the current password"
          />
        </el-form-item>

        <el-form-item label="New Password" prop="newPassword">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            show-password
            placeholder="Please enter the new password"
          />
        </el-form-item>

        <el-form-item label="Confirm Password" prop="confirmPassword">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            show-password
            placeholder="Please confirm the new password"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="cancelPasswordChange">Cancel</el-button>
          <el-button type="primary" @click="confirmPasswordChange">Confirm</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

// 用户信息
const userInfo = ref({
  email: '',
  fullName: ''
})

// 表单数据
const form = reactive({
  email: '',
  fullName: ''
})

// 密码修改相关
const passwordDialogVisible = ref(false)
const passwordFormRef = ref(null)
const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 密码表单验证规则
const passwordRules = {
  currentPassword: [
    { required: true, message: 'Please enter the current password', trigger: 'blur' }
  ],
  newPassword: [
    { required: true, message: 'Please enter the new password', trigger: 'blur' },
    { min: 6, message: 'The password length should be at least 6 characters', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: 'Please confirm the new password', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('The passwords entered twice are inconsistent'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const uploadHeaders = {
  'Content-Type': 'application/json'
}

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const res = await axios.get('/user/me', { headers: uploadHeaders })
    const userData = res.data
    Object.assign(userInfo.value, userData)
    Object.assign(form, userData)
    ElMessage.success('Loaded successfully')
  } catch (err) {
    ElMessage.error('Failed to obtain user information')
  }
}

// 显示密码修改弹窗
const showPasswordDialog = () => {
  passwordDialogVisible.value = true
  resetPasswordForm()
}

// 重置密码表单
const resetPasswordForm = () => {
  passwordForm.currentPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmPassword = ''
  if (passwordFormRef.value) passwordFormRef.value.clearValidate()
}

// 关闭密码弹窗
const handlePasswordDialogClose = () => {
  ElMessageBox.confirm('Are you sure you want to close the password modification window?', 'Notify', {
    confirmButtonText: 'Confirm',
    cancelButtonText: 'Cancel',
    type: 'warning'
  }).then(() => {
    passwordDialogVisible.value = false
    resetPasswordForm()
  }).catch(() => {})
}

// 取消密码修改
const cancelPasswordChange = () => {
  passwordDialogVisible.value = false
  resetPasswordForm()
}

// 确认密码修改
const confirmPasswordChange = async () => {
  if (!passwordFormRef.value) return
  try {
    await passwordFormRef.value.validate()
    await axios.put('/user/change-password', {
      currentPassword: passwordForm.currentPassword,
      newPassword: passwordForm.newPassword
    }, {
      headers: uploadHeaders,
      withCredentials: true
    })
    ElMessage.success('Password modified successfully')
    passwordDialogVisible.value = false
    resetPasswordForm()
  } catch (error) {
    if (error.response) {
      ElMessage.error(error.response.data.message || 'Password modification failed')
    } else if (error.message) {
      return
    } else {
      ElMessage.error('Password modification failed')
    }
  }
}

onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.user-info-page {
  max-width: 500px;
  margin: 50px auto;
  padding: 20px;
  display: flex;
  flex-direction: column;
  align-items: center; /* 居中所有子项，包括标题 */
}


.info-card {
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

</style>