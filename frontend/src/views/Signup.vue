<template>
  <div class="signup-wrapper">
    <!-- Logo image area -->
    <img :src="logo" alt="Logo" style="width: 100px; height: 100px; object-fit: contain; margin-bottom: 50px;" />
    <!-- Page title -->
    <h2 class="page-title">Let's get started!</h2>

    <!-- Signup form container -->
    <div class="signup-container">
      <h2>Register</h2>

      <!--  Element Plus form -->
      <el-form
        ref="signupForm"
        :model="form"
        :rules="rules"
        label-position="top"
        class="signup-form"
      >
        <!-- Email input -->
        <el-form-item label="Email:" prop="email">
          <el-input
            v-model="form.email"
            placeholder="Please enter your email"
          />
        </el-form-item>

        <!-- Username input -->
        <el-form-item label="Username:" prop="username">
          <el-input
            v-model="form.username"
            placeholder="Please enter your username"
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

        <!-- Confirm password input -->
        <el-form-item label="Confirm Password:" prop="confirmPassword">
          <el-input
            v-model="form.confirmPassword"
            type="password"
            placeholder="Please confirm your password"
          />
        </el-form-item>

        <!--  Form footer buttons -->
        <div class="form-footer">
          <el-button type="text" @click="goToLogin">Back to login</el-button>
          <el-button type="primary" @click="handleSignup">Register</el-button>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
// Vue API / Vue API
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus' 
import logo from '@/assets/imgs/logo.png'

// Router instance
const router = useRouter()

// Form reference
const signupForm = ref(null)

// Form data
const form = ref({
  email: '',
  username: '',
  password: '',
  confirmPassword: ''
})

// Form validation rules
const rules = {
  email: [
    { required: true, message: 'Please enter email', trigger: 'blur' }
  ],
  username: [
    { required: true, message: 'Please enter username', trigger: 'blur' },
    {
      validator: (rule, value) => value.length <= 15,
      message: 'Username must be less than 15 characters',
      trigger: 'blur'
    }
  ],
  password: [
    { required: true, message: 'Please enter password', trigger: 'blur' },
    {
      validator: (rule, value) => value.length >= 6,
      message: 'Password must be at least 6 characters',
      trigger: 'blur'
    }
  ],
  confirmPassword: [
    { required: true, message: 'Please confirm password', trigger: 'blur' },
    {
      validator: (rule, value) => value === form.value.password,
      message: 'Passwords do not match',
      trigger: 'blur'
    }
  ]
}

// Signup handler
const handleSignup = () => {
  signupForm.value.validate(async (valid) => {
    if (valid) {
      const res = await fetch('http://localhost:5020/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: form.value.email,
          username: form.value.username,
          password: form.value.password,
          confirm_password: form.value.confirmPassword
        })
      })

      if (res.ok) {
        // Success message
        ElMessage({
          message: 'Register success!',
          type: 'success',
          duration: 2000
        })
        // Redirect after 2 seconds
        setTimeout(() => router.push('/login'), 2000)
      } else {
        // Error message
        ElMessage({
          message: 'Register failed. Please try again.',
          type: 'error'
        })
      }
    }
  })
}

//  Go to login page
const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
/*  Page wrapper */
.signup-wrapper {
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

/* Signup form container */
.signup-container {
  max-width: 400px;
  width: 100%;
  padding: 30px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 0 10px rgba(0,0,0,0.1);
  text-align: center;
}

/* Form styles */
.signup-form {
  text-align: left;
}

h2 {
  margin-bottom: 20px;
}

/*  Form footer */
.form-footer {
  margin-top: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
