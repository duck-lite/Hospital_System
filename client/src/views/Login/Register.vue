<template>
  <div class="register-container">
    <div class="register-box">
      <div class="logo-section">
        <el-icon size="40" color="#fff"><UserFilled /></el-icon>
        <h1>患者注册</h1>
      </div>
      <div class="register-content">
        <el-form :model="registerForm" ref="registerFormRef" :rules="rules" label-width="100px">
          <el-form-item label="姓名" prop="name">
            <el-input v-model="registerForm.name" placeholder="请输入真实姓名" />
          </el-form-item>

          <el-form-item label="性别" prop="gender">
            <el-radio-group v-model="registerForm.gender">
              <el-radio label="男">男</el-radio>
              <el-radio label="女">女</el-radio>
            </el-radio-group>
          </el-form-item>

          <el-form-item label="身份证号" prop="id_card">
            <el-input v-model="registerForm.id_card" placeholder="请输入18位身份证号" maxlength="18" />
          </el-form-item>

          <el-form-item label="手机号" prop="phone">
            <el-input v-model="registerForm.phone" placeholder="请输入11位手机号" maxlength="11" />
          </el-form-item>

          <el-form-item label="出生日期" prop="birth_date">
            <el-date-picker
              v-model="registerForm.birth_date"
              type="date"
              placeholder="选择出生日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              style="width: 100%"
            />
          </el-form-item>

          <el-form-item label="密码" prop="password">
            <el-input
              v-model="registerForm.password"
              type="password"
              placeholder="请输入密码（至少6位）"
              show-password
            />
          </el-form-item>

          <el-form-item label="确认密码" prop="confirmPassword">
            <el-input
              v-model="registerForm.confirmPassword"
              type="password"
              placeholder="请再次输入密码"
              show-password
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" class="register-btn" @click="handleRegister" :loading="loading">
              注册
            </el-button>
            <el-button class="back-btn" @click="goToLogin">返回登录</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { register } from '@/api/patient'

const router = useRouter()
const registerFormRef = ref(null)
const loading = ref(false)

const registerForm = reactive({
  name: '',
  gender: '男',
  id_card: '',
  phone: '',
  birth_date: '',
  password: '',
  confirmPassword: ''
})

// 验证身份证号
const validateIdCard = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入身份证号'))
  } else if (!/^\d{17}[\dXx]$/.test(value)) {
    callback(new Error('请输入正确的18位身份证号'))
  } else {
    callback()
  }
}

// 验证手机号
const validatePhone = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请输入手机号'))
  } else if (!/^1[3-9]\d{9}$/.test(value)) {
    callback(new Error('请输入正确的11位手机号'))
  } else {
    callback()
  }
}

// 验证确认密码
const validateConfirmPassword = (rule, value, callback) => {
  if (!value) {
    callback(new Error('请再次输入密码'))
  } else if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' },
    { min: 2, max: 50, message: '姓名长度在2-50个字符', trigger: 'blur' }
  ],
  gender: [{ required: true, message: '请选择性别', trigger: 'change' }],
  id_card: [{ required: true, validator: validateIdCard, trigger: 'blur' }],
  phone: [{ required: true, validator: validatePhone, trigger: 'blur' }],
  birth_date: [{ required: true, message: '请选择出生日期', trigger: 'change' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ],
  confirmPassword: [{ required: true, validator: validateConfirmPassword, trigger: 'blur' }]
}

const handleRegister = () => {
  registerFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true

      try {
        // 调用注册API
        const response = await register({
          name: registerForm.name,
          gender: registerForm.gender,
          id_card: registerForm.id_card,
          phone: registerForm.phone,
          birth_date: registerForm.birth_date,
          password: registerForm.password
        })

        if (response.data) {
          ElMessage.success('注册成功！请登录')
          setTimeout(() => {
            router.push('/login')
          }, 1500)
        }
      } catch (error) {
        console.error('注册失败:', error)
        
        if (error.response && error.response.data) {
          const errorMsg = error.response.data.error
          if (errorMsg.includes('ID card already registered')) {
            ElMessage.error('该身份证号已注册')
          } else if (errorMsg.includes('Phone number already registered')) {
            ElMessage.error('该手机号已注册')
          } else {
            ElMessage.error(errorMsg || '注册失败')
          }
        } else if (error.message === 'Network Error') {
          ElMessage.error('无法连接到服务器，请确保后端服务已启动')
        } else {
          ElMessage.error('注册失败，请稍后重试')
        }
      } finally {
        loading.value = false
      }
    }
  })
}

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.register-box {
  width: 500px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  overflow: hidden;
}

.logo-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 30px;
  text-align: center;
  color: white;
}

.logo-section h1 {
  margin: 10px 0 0;
  font-size: 24px;
  letter-spacing: 2px;
}

.register-content {
  padding: 30px;
  max-height: 600px;
  overflow-y: auto;
}

.register-btn {
  width: 48%;
  height: 40px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.register-btn:hover {
  opacity: 0.9;
}

.back-btn {
  width: 48%;
  height: 40px;
  margin-left: 4%;
}

:deep(.el-form-item) {
  margin-bottom: 20px;
}

:deep(.el-form-item__label) {
  font-weight: 500;
}

/* 滚动条样式 */
.register-content::-webkit-scrollbar {
  width: 6px;
}

.register-content::-webkit-scrollbar-thumb {
  background: #667eea;
  border-radius: 3px;
}

.register-content::-webkit-scrollbar-track {
  background: #f1f1f1;
}
</style>






