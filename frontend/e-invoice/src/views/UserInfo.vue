<template>
    <div class="user-info-page">
      <h2 class="title">User Information</h2>
  
      <el-card class="info-card" shadow="hover">
        <el-form :model="form" label-width="120px" class="info-form">
          <el-form-item label="Avatar" class="top-avatar">
            <el-upload
              class="avatar-uploader"
              action="/user/upload-avatar"
              :show-file-list="false"
              :on-success="handleAvatarSuccess"
              :headers="uploadHeaders"
            >
              <img v-if="form.avatarUrl" :src="form.avatarUrl" class="avatar" />
              <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
            </el-upload>
          </el-form-item>
  
          <el-form-item label="Email">
            <el-input v-model="form.email" disabled />
          </el-form-item>
  
          <el-form-item label="Full Name">
            <el-input v-model="form.fullName" />
          </el-form-item>
  
          <el-form-item label="Phone Number">
            <el-input v-model="form.phoneNumber" />
          </el-form-item>
  
          <el-form-item label="New Password">
            <el-input v-model="form.newPassword" type="password" show-password placeholder="Leave blank to keep current" />
          </el-form-item>
  
          <el-form-item label="Confirm Password">
            <el-input v-model="form.confirmPassword" type="password" show-password />
          </el-form-item>
  
          <el-form-item>
            <el-button type="primary" @click="updateUser">Update</el-button>
            <el-button @click="resetForm">Reset</el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue'
  import axios from 'axios'
  import { ElMessage } from 'element-plus'
  import { Plus } from '@element-plus/icons-vue'
  
  const form = ref({
    email: '',
    fullName: '',
    phoneNumber: '',
    companyName: '',
    avatarUrl: '',
    newPassword: '',
    confirmPassword: ''
  })
  
  const originalData = ref({})
  
  const uploadHeaders = {
    Authorization: localStorage.getItem('token') ? `Bearer ${localStorage.getItem('token')}` : ''
  }
  
  const fetchUserInfo = async () => {
    try {
      const res = await axios.get('/user/me')
      Object.assign(form.value, res.data)
      originalData.value = { ...res.data }
    } catch (err) {
      ElMessage.error('Failed to load user info')
    }
  }
  
  const handleAvatarSuccess = (response) => {
    if (response && response.url) {
      form.value.avatarUrl = response.url
      ElMessage.success('Avatar uploaded')
    } else {
      ElMessage.error('Failed to upload avatar')
    }
  }
  
  const updateUser = async () => {
    if (form.value.newPassword && form.value.newPassword !== form.value.confirmPassword) {
      ElMessage.error('Passwords do not match')
      return
    }
  
    const payload = {
      fullName: form.value.fullName,
      phoneNumber: form.value.phoneNumber,
      companyName: form.value.companyName,
      avatarUrl: form.value.avatarUrl,
      ...(form.value.newPassword ? { password: form.value.newPassword } : {})
    }
  
    try {
      await axios.put('/user/me', payload)
      ElMessage.success('User info updated')
      originalData.value = { ...form.value }
      form.value.newPassword = ''
      form.value.confirmPassword = ''
    } catch (err) {
      ElMessage.error('Failed to update info')
    }
  }
  
  const resetForm = () => {
    form.value = {
      ...originalData.value,
      newPassword: '',
      confirmPassword: ''
    }
  }
  
  onMounted(fetchUserInfo)
  </script>
  
  <style scoped>
  .user-info-page {
    max-width: 600px;
    margin: 20px auto 40px;
    padding: 10px;
  }
  
  .title {
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 10px;
    text-align: center;
  }
  
  .info-card {
    padding: 20px;
  }
  
  .info-form {
    max-width: 100%;
  }
  
  .avatar-uploader {
    display: inline-block;
    width: 100px;
    height: 100px;
    border: 1px dashed #d9d9d9;
    border-radius: 6px;
    cursor: pointer;
    overflow: hidden;
  }
  
  .avatar-uploader-icon {
    font-size: 28px;
    color: #8c939d;
    line-height: 100px;
    text-align: center;
  }
  
  .avatar {
    width: 100px;
    height: 100px;
    display: block;
    border-radius: 6px;
    object-fit: cover;
  }
  
  .top-avatar {
    margin-bottom: 10px;
    justify-content: center;
  }
  </style>
  