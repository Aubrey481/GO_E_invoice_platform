<template>
  <div style="background-color: #DBF4FF; min-height: 100vh;">
    <!-- header -->
    <div
      style="height: 100px; background-color: #DBF4FF; display: flex; align-items: center; justify-content: center; position: relative;">

      <!-- 居中的标题 -->
      <div style="display: flex; align-items: center; gap: 12px; padding: 10px;">
      <!-- LOGO 图片区域 -->
      <img :src="logo" alt="Logo" style="width: 100px; height: 100px; object-fit: contain;" />
      <!-- 标题文字 -->
      <h1 style="font-size: 24px; font-style: italic; font-weight: bold; color: black;">
        GO E-INVOICE
      </h1>
    </div>

      <!-- 右上角用户按钮 -->
      <div style="position: absolute; top: 20px; right: 30px;">
        <div @click="toggleUserMenu"
          style="background-color: #0689d5; color: white; padding: 10px 20px; border-radius: 50%; text-align: center; cursor: pointer;">
          USER
        </div>

        <!-- 下拉菜单 -->
        <div v-if="showUserMenu" style="margin-top: 5px; background-color: #D9D9D9; padding: 10px; width: 150px;">
          <div style="padding: 5px 0; cursor: pointer;" @click="goToUserInfo">User Information</div>
          <div style="padding: 5px 0; cursor: pointer;" @click="goToLogin">Log out</div>
        </div>
      </div>
    </div>

    <!-- below area -->
    <div style="display: flex;">
      <!-- Navigation -->
      <div v-if="showSidebar" style="width: 240px;">
        <el-menu default-active="/manager/home" style="min-height: calc(100vh - 100px); background-color: #D9D9D9;"
          router>
          <div style="padding: 10px; font-weight: bold; cursor: pointer;" @click="toggleSidebar">
            ◀ Hide navigation bar
          </div>
          <el-menu-item index="/manager/home"><el-icon>
              <House />
            </el-icon> Homepage</el-menu-item>
          <el-menu-item index="/manager/history"><el-icon>
              <Edit />
            </el-icon> Create an Invoice</el-menu-item>
          <el-menu-item index="/manager/my">
            <el-icon size="20px" color="#00f">
              <Management />
            </el-icon>
            My Invoices</el-menu-item>
          <el-menu-item index="/manager/create">
            <el-icon size="20px" color="#00f">
                <Document />
            </el-icon>Send History</el-menu-item>
        </el-menu>
      </div>
      <!-- end of Navigation -->

      <!-- Main content -->
      <div :style="showSidebar ? 'flex-grow: 1; padding: 20px;' : 'width: 100%; padding: 20px;'">
        <!-- 当导航栏隐藏时，显示一个“Show navigation bar”按钮 -->
        <div v-if="!showSidebar" style="margin-bottom: 10px;">
          <button @click="toggleSidebar" style="padding: 5px 10px; font-weight: bold;">▶ Show navigation bar</button>
        </div>
        <router-view />
      </div>
      <!-- end of data rendering -->
    </div>
    <!-- end of below area -->
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { Reading, Collection } from '@element-plus/icons-vue';
import logo from '@/assets/imgs/logo.png'

const router = useRouter()

// 控制侧边栏显示隐藏
const showSidebar = ref(true)
const toggleSidebar = () => {
  showSidebar.value = !showSidebar.value
}

// 控制用户菜单显示隐藏
const showUserMenu = ref(false)
const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

// 点击 User Information 跳转
const goToUserInfo = () => {
  showUserMenu.value = false
  router.push('/manager/userinfo')
}

// 点击 Log out 跳转
const goToLogin = () => {
  showUserMenu.value = false
  router.push('/login')
}
</script>
