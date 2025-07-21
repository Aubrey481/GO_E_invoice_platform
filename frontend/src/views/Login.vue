<template>
  <!-- 外层大背景容器 -->
  <div class="login-wrapper">
    <!-- LOGO 图片区域 -->
    <img :src="logo" alt="Logo" style="width: 100px; height: 100px; object-fit: contain; margin-bottom: 50px;" />
    <!-- 页面顶部大标题 -->
    <h1 class="page-title">Welcome to GO E-INVOICE</h1>

    <!-- 登录表单容器 -->
    <div class="login-container">
      <h2>Login</h2>

      <el-form
        ref="loginForm"
        :model="form"
        :rules="rules"
        label-position="top"
        class="login-form"
      >
        <el-form-item label="Account number(email):" prop="email">
          <el-input
            v-model="form.email"
            placeholder="Please enter your account number"
          />
        </el-form-item>

        <el-form-item label="Password:" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="Please enter your password"
          />
        </el-form-item>

        <div class="form-footer">
          <el-button type="text" @click="goToSignup">Register</el-button>
          <el-button type="primary" @click="handleLogin">Login</el-button>
        </div>

      </el-form>

      <p>{{ message }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import logo from '@/assets/imgs/logo.png'

const router = useRouter()

const loginForm = ref(null)
const form = ref({
  email: '',
  password: ''
})
const rules = {
  email: [{ required: true, message: 'Please enter account number', trigger: 'blur' }],
  password: [
    { required: true, message: 'Please enter password', trigger: 'blur' },
    {
      validator: (rule, value) => value.length >= 6,
      message: 'Password must be at least 6 characters',
      trigger: 'blur'
    }
  ]
}
const message = ref('')

const handleLogin = () => {
  loginForm.value.validate(async (valid) => {
    if (valid) {
      try {
        const res = await fetch('http://localhost:5020/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(form.value)
        })
        const data = await res.json()

        if (res.ok && data.access_token) {
          localStorage.setItem('access_token', data.access_token)
        }

        console.log('Login response data:', data)

        if (!res.ok) {
          const msg = data.error?.message || ''
          if (msg.toLowerCase().includes('email')) {
            ElMessage.error('Email does not exist, please check.')
          } else if (msg.toLowerCase().includes('password')) {
            ElMessage.error('Incorrect password')
          } else {
            ElMessage.error('Login failed.')
          }
        } else {
          // 保存用户信息
          localStorage.setItem('userInfo', JSON.stringify({
            email: data.email,
            username: data.username
          }))

          localStorage.setItem('userId', data.user_id)
          ElMessage.success('Login success!')
          setTimeout(() => router.push('/manager/home'), 1000)
        }
      } catch (e) {
        ElMessage.error('Network error')
      }
    }
  })
}


const goToSignup = () => {
  router.push('/signup')
}
</script>

<style scoped>
/* 外层容器：背景色 + 高度撑满 + 居中 */
.login-wrapper {
  background-color: #DBF4FF;  /* 浅蓝背景 */
  min-height: 100vh;          /* 高度撑满视口 */
  padding: 40px;
  display: flex;
  flex-direction: column;     /* 垂直排列：先标题再表单 */
  align-items: center;        /* 水平居中 */
  justify-content: center;    /* 垂直居中 */
}

.login-wrapper {
  background-color: #DBF4FF;
  min-height: 100vh;
  padding: 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.page-title {
  font-size: 40px;  /* 比之前更大 */
  font-weight: bold;
  margin-bottom: 50px; /* 下方间距加大 */
  margin-top: -40px;  /* 👈 上移一些：负的 margin-top 把标题往上拉 */
}

.login-container {
  max-width: 400px;
  width: 100%;
  padding: 30px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 0 10px rgba(0,0,0,0.1);
  text-align: center;
}

h2 {
  margin-bottom: 20px;
}

.login-form {
  text-align: left;
}

.form-footer {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}


/* 表单容器 */
.login-container {
  max-width: 400px;
  width: 100%;
  padding: 30px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 0 10px rgba(0,0,0,0.1);
  text-align: center;
}

/* 表单内部左对齐 */
.login-form {
  text-align: left;
}

h2 {
  margin-bottom: 20px;
}

.form-footer {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
