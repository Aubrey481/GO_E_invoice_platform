<template>
  <!--  Outer background container -->
  <div class="login-wrapper">
    <!-- Logo image -->
    <img :src="logo" alt="Logo" style="width: 100px; height: 100px; object-fit: contain; margin-bottom: 50px;" />
    <!-- Page main title -->
    <h1 class="page-title">Welcome to GO E-INVOICE</h1>

    <!-- Login form container -->
    <div class="login-container">
      <h2>Login</h2>

      <!-- Element Plus form -->
      <el-form
        ref="loginForm"
        :model="form"
        :rules="rules"
        label-position="top"
        class="login-form"
      >
        <!-- Email input -->
        <el-form-item label="Account number(email):" prop="email">
          <el-input
            v-model="form.email"
            placeholder="Please enter your email"
          />
        </el-form-item>

        <!-- Password input -->
        <el-form-item label="Password:" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="Please enter your password"
          />
        </el-form-item>

        <!--  Footer buttons -->
        <div class="form-footer">
          <el-button type="text" @click="goToSignup">Register</el-button>
          <el-button type="primary" @click="handleLogin">Login</el-button>
        </div>

      </el-form>

      <!-- Message display -->
      <p>{{ message }}</p>
    </div>
  </div>
</template>

<script setup>
// Import dependencies
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import logo from '@/assets/imgs/logo.png'
import { ElMessage } from 'element-plus'

// Router instance
const router = useRouter()

// Form reference
const loginForm = ref(null)
// Form data
const form = ref({
  email: '',
  password: ''
})
// Form validation rules
const rules = {
  email: [{ required: true, message: 'Please enter email', trigger: 'blur' }],
  password: [
    { required: true, message: 'Please enter password', trigger: 'blur' },
    {
      validator: (rule, value) => value.length >= 6,
      message: 'Password must be at least 6 characters',
      trigger: 'blur'
    }
  ]
}
// Message
const message = ref('')

// Login handler
const handleLogin = () => {
  loginForm.value.validate(async (valid) => {
    if (valid) {
      try {
        // Send login request
        const res = await fetch('http://localhost:5020/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(form.value)
        })
        const data = await res.json()

        // Save token
        if (res.ok && data.access_token) {
          localStorage.setItem('access_token', data.access_token)
        }

        console.log('Login response data:', data)

        // Error message
        if (!res.ok) {
          const msg = data.error?.message || ''
          ElMessage.error(msg || 'Login failed.')
        } else {
          //  Save user info
          localStorage.setItem('userInfo', JSON.stringify({
            email: data.email,
            username: data.username
          }))
          localStorage.setItem('userId', data.user_id)

          ElMessage.success('Login success!')
          // Delay navigation
          setTimeout(() => router.push('/manager/home'), 1000)
        }
      } catch (e) {
        ElMessage.error('Network error')
      }
    }
  })
}

// Go to signup page
const goToSignup = () => {
  router.push('/signup')
}
</script>

<style scoped>
/* Outer container */
.login-wrapper {
  background-color: #DBF4FF;
  min-height: 100vh;
  padding: 40px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

/* Page title */
.page-title {
  font-size: 40px;  
  font-weight: bold;
  margin-bottom: 50px; 
  margin-top: -40px;  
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

/*  Form left align */
.login-form {
  text-align: left;
}

/*  Form footer */
.form-footer {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
