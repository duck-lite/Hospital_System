<template>
  <div class="login-container">
    <div class="login-box">
      <div class="logo-section">
        <el-icon size="40" color="#fff"><FirstAidKit /></el-icon>
        <h1>智慧医院系统</h1>
      </div>
      <div class="login-content">
        <div class="role-selector">
          <div 
            :class="['role-item', loginForm.role === 'patient' ? 'active' : '']" 
            @click="loginForm.role = 'patient'"
          >
            患者登录
          </div>
          <div 
            :class="['role-item', loginForm.role === 'doctor' ? 'active' : '']" 
            @click="loginForm.role = 'doctor'"
          >
            医生/管理员
          </div>
        </div>

        <el-form :model="loginForm" ref="loginFormRef" :rules="rules">
          <el-form-item prop="username">
            <el-input 
              v-model="loginForm.username" 
              placeholder="请输入账号" 
              prefix-icon="User"
            />
          </el-form-item>
          
          <el-form-item prop="password">
            <el-input 
              v-model="loginForm.password" 
              type="password" 
              placeholder="请输入密码" 
              prefix-icon="Lock" 
              show-password
            />
          </el-form-item>
          <el-button 
            type="primary" 
            class="login-btn" 
            @click="handleLogin"
            :loading="loading"
          >
            {{ loginForm.role === 'patient' ? '进入患者端' : '进入管理系统' }}
          </el-button>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { User, Lock, FirstAidKit } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loginFormRef = ref(null)
const loading = ref(false)

const loginForm = reactive({
  username: '',
  password: '',
  role: 'patient' // 默认患者
})

const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = () => {
  loginFormRef.value.validate((valid) => {
    if (valid) {
      loading.value = true
      
      setTimeout(() => {
        loading.value = false
        if (loginForm.role === 'patient') {
          console.log('跳转至患者界面')
          router.push({ name: 'Patient',query: { userId: loginForm.username } }) 
        } else {
          console.log('跳转至医生/管理员界面')
          router.push({ name: 'Admin',query: { userId: loginForm.username } })  
        }
        ElMessage.success('登录成功')
      }, 1000)
    }
  })
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f5f7f9;
}

.login-box {
  width: 400px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.logo-section {
  background-color: #545c64;
  padding: 30px;
  text-align: center;
  color: white;
}

.logo-section h1 {
  margin: 10px 0 0;
  font-size: 22px;
  letter-spacing: 2px;
}

.login-content {
  padding: 30px;
}

.role-selector {
  display: flex;
  border: 1px solid #eee; 
  border-radius: 4px;
  margin-bottom: 25px;
  overflow: hidden;
}

.role-item {
  flex: 1;
  text-align: center;
  padding: 10px 0;
  cursor: pointer;
  transition: all 0.3s ease;
  font-size: 14px;
  color: #666;
  background: #fafafa;
}

.role-item.active {
  background-color: #545c64; 
  color: white;
}


.login-btn {
  width: 100%;
  height: 40px;
  margin-top: 10px;
  background-color: #545c64;
  border-color: #545c64;
}

.login-btn:hover {
  background-color: #67707a;
  border-color: #67707a;
}

/* 输入框间距 */
:deep(.el-form-item) {
  margin-bottom: 20px;
}
</style>