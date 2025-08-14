<template>
  <div class="layout-container">
    <!-- Top navigation bar (fixed) -->
    <div class="header-bar">
      <!--  Logo + title -->
      <div style="display: flex; align-items: center; gap: 12px;">
        <img :src="logo" alt="Logo" style="width: 80px; height: 80px; object-fit: contain;" />
        <h1 style="font-size: 24px; font-style: italic; font-weight: bold; color: black;">GO E-INVOICE</h1>
      </div>

      <!--  Top-right controls -->
      <div style="display: flex; align-items: center; gap: 16px; position: absolute; right: 30px;">
        <!-- Sidebar toggle button -->
        <el-button size="large" type="primary" plain :icon="Menu" @click="toggleSidebar">
          {{ showSidebar ? 'Hide Sidebar' : 'Show Sidebar' }}
        </el-button>

        <!-- User menu button -->
        <el-button size="large" type="primary" circle @click="toggleUserMenu">
          <el-icon><UserFilled /></el-icon>
        </el-button>

        <!--  User dropdown menu -->
        <div v-if="showUserMenu"
          style="position: absolute; top: 60px; right: 0; background-color: #D9D9D9; padding: 10px; width: 150px; z-index: 10;">
          <div style="padding: 5px 0; cursor: pointer;" @click="goToUserInfo">User Information</div>
          <div style="padding: 5px 0; cursor: pointer;" @click="goToLogin">Log out</div>
        </div>
      </div>
    </div>

    <!--  Main content area -->
    <div class="main-content">
      <!--  Sidebar -->
      <div v-if="showSidebar" class="sidebar">
        <el-menu default-active="/manager/home" router style="height: 100%; border-right: none;">
          <el-menu-item index="/manager/home"><el-icon><House /></el-icon> Homepage</el-menu-item>
          <el-menu-item index="/manager/history"><el-icon><Edit /></el-icon> Create an Invoice</el-menu-item>
          <el-menu-item index="/manager/my"><el-icon><Management /></el-icon> My Invoices</el-menu-item>
          <el-menu-item index="/manager/create"><el-icon><Document /></el-icon> Send History</el-menu-item>
        </el-menu>
      </div>

      <!--  Router view area -->
      <div class="router-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
//  Vue utils
import { ref } from 'vue'
import { useRouter } from 'vue-router'

//  Logo image
import logo from '@/assets/imgs/logo.png'

// Icons
import { House, Edit, Management, Document, UserFilled, Menu } from '@element-plus/icons-vue'

//  Router instance
const router = useRouter()

// Sidebar visibility
const showSidebar = ref(true)
const toggleSidebar = () => {
  showSidebar.value = !showSidebar.value
}

// User menu visibility
const showUserMenu = ref(false)
const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

//  Go to user info
const goToUserInfo = () => {
  showUserMenu.value = false
  router.push('/manager/userinfo')
}

// Logout and go to login
const goToLogin = () => {
  showUserMenu.value = false
  router.push('/login')
}
</script>

<style scoped>
/* Page layout */
.layout-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

/*  Header bar */
.header-bar {
  height: 100px;
  background: linear-gradient(to right,#a1d5ec, #99bff5);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.1);
}

/* Main content */
.main-content {
  display: flex;
  flex-grow: 1;
  margin-top: 100px;
  height: calc(100vh - 100px);
  overflow: hidden;
  background-color: #DBF4FF;
}

/*  Sidebar */
.sidebar {
  width: 240px;
  background-color: #D9D9D9;
  height: 100%;
  overflow-y: auto;
}

/*  Router content */
.router-content {
  flex-grow: 1;
  padding: 20px;
  overflow-y: auto;
}
</style>
