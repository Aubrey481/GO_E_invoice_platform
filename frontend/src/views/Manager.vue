<template>
  <div class="layout-container">
    <!-- 顶部导航栏（固定） -->
    <div class="header-bar">
      <!-- LOGO + 标题 -->
      <div style="display: flex; align-items: center; gap: 12px;">
        <img :src="logo" alt="Logo" style="width: 80px; height: 80px; object-fit: contain;" />
        <h1 style="font-size: 24px; font-style: italic; font-weight: bold; color: black;">GO E-INVOICE</h1>
      </div>

      <!-- 右上角功能区域：切换侧边栏按钮 + 用户按钮 -->
      <div style="display: flex; align-items: center; gap: 16px; position: absolute; right: 30px;">
        <!-- 侧边栏按钮（统一 Element 风格） -->
        <el-button size="large" type="primary" plain :icon="Menu" @click="toggleSidebar">
          {{ showSidebar ? 'Hide Sidebar' : 'Show Sidebar' }}
        </el-button>

        <!-- 用户按钮（圆形样式，带图标） -->
        <el-button size="large" type="primary" circle @click="toggleUserMenu">
          <el-icon><UserFilled /></el-icon>
        </el-button>

        <!-- 用户下拉菜单 -->
        <div v-if="showUserMenu"
          style="position: absolute; top: 60px; right: 0; background-color: #D9D9D9; padding: 10px; width: 150px; z-index: 10;">
          <div style="padding: 5px 0; cursor: pointer;" @click="goToUserInfo">User Information</div>
          <div style="padding: 5px 0; cursor: pointer;" @click="goToLogin">Log out</div>
        </div>
      </div>
    </div>

    <!-- 主体区域：左侧导航栏 + 主内容区 -->
    <div class="main-content">
      <!-- 侧边栏（可隐藏） -->
      <div v-if="showSidebar" class="sidebar">
        <el-menu default-active="/manager/home" router style="height: 100%; border-right: none;">
          <el-menu-item index="/manager/home"><el-icon><House /></el-icon> Homepage</el-menu-item>
          <el-menu-item index="/manager/history"><el-icon><Edit /></el-icon> Create an Invoice</el-menu-item>
          <el-menu-item index="/manager/my"><el-icon><Management /></el-icon> My Invoices</el-menu-item>
          <el-menu-item index="/manager/create"><el-icon><Document /></el-icon> Send History</el-menu-item>
        </el-menu>
      </div>

      <!-- 主内容展示区 -->
      <div class="router-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
// 导入 Vue 工具
import { ref } from 'vue'
import { useRouter } from 'vue-router'

// 导入 LOGO 图片
import logo from '@/assets/imgs/logo.png'

// 导入 Element Plus 图标组件
import { House, Edit, Management, Document, UserFilled, Menu } from '@element-plus/icons-vue'

// 使用路由
const router = useRouter()

// 控制侧边栏显示/隐藏
const showSidebar = ref(true)
const toggleSidebar = () => {
  showSidebar.value = !showSidebar.value
}

// 控制用户菜单显示/隐藏
const showUserMenu = ref(false)
const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

// 跳转用户信息页
const goToUserInfo = () => {
  showUserMenu.value = false
  router.push('/manager/userinfo')
}

// 登出并跳转登录页
const goToLogin = () => {
  showUserMenu.value = false
  router.push('/login')
}
</script>

<style scoped>
/* 页面整体布局容器 */
.layout-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

/* 顶部导航栏样式 */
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

/* 主体内容区域 */
.main-content {
  display: flex;
  flex-grow: 1;
  margin-top: 100px;
  height: calc(100vh - 100px);
  overflow: hidden;
  background-color: #DBF4FF;
}

/* 侧边导航栏 */
.sidebar {
  width: 240px;
  background-color: #D9D9D9;
  height: 100%;
  overflow-y: auto;
}

/* 主内容区域，可滚动 */
.router-content {
  flex-grow: 1;
  padding: 20px;
  overflow-y: auto;
}
</style>
