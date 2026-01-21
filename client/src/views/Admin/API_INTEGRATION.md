# Admin 前端API集成指南

本文档说明如何在Vue前端中集成后端API接口

---

## 📦 安装依赖

确保已安装 axios：

```bash
npm install axios
```

---

## 🔧 配置 Axios

在 `src/` 目录下创建 `api/request.js`：

```javascript
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const request = axios.create({
  baseURL: 'http://localhost:5000/api',
  timeout: 10000
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    // 可以在这里添加token等认证信息
    // config.headers['Authorization'] = 'Bearer ' + getToken()
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('响应错误:', error)
    ElMessage.error(error.response?.data?.error || '请求失败')
    return Promise.reject(error)
  }
)

export default request
```

---

## 📁 创建 API 模块

在 `src/api/` 目录下创建 `admin.js`：

```javascript
import request from './request'

// ============================================
// 1. Dashboard API
// ============================================

// 获取仪表盘统计数据
export function getDashboardStats() {
  return request({
    url: '/admin/dashboard/stats',
    method: 'get'
  })
}

// 获取候诊室实时状态
export function getWaitingRoomsStatus() {
  return request({
    url: '/admin/dashboard/waiting-rooms',
    method: 'get'
  })
}

// 获取今日排班概览
export function getTodaySchedules() {
  return request({
    url: '/admin/dashboard/today-schedules',
    method: 'get'
  })
}

// ============================================
// 2. Registration API
// ============================================

// 获取挂号列表
export function getRegistrations(params) {
  return request({
    url: '/admin/registrations',
    method: 'get',
    params
  })
}

// 新增挂号
export function createRegistration(data) {
  return request({
    url: '/admin/registrations',
    method: 'post',
    data
  })
}

// 修改挂号
export function updateRegistration(regId, data) {
  return request({
    url: `/admin/registrations/${regId}`,
    method: 'put',
    data
  })
}

// 退号
export function cancelRegistration(regId) {
  return request({
    url: `/admin/registrations/${regId}/cancel`,
    method: 'post'
  })
}

// ============================================
// 3. Waiting & Triage API
// ============================================

// 获取候诊队列
export function getWaitingQueue(waitingRoomId) {
  return request({
    url: `/admin/waiting/queue/${waitingRoomId}`,
    method: 'get'
  })
}

// 呼叫患者
export function callPatient(data) {
  return request({
    url: '/admin/waiting/call',
    method: 'post',
    data
  })
}

// 过号处理
export function skipPatient(data) {
  return request({
    url: '/admin/waiting/skip',
    method: 'post',
    data
  })
}

// 确认进入诊室
export function confirmEnter(data) {
  return request({
    url: '/admin/waiting/confirm-enter',
    method: 'post',
    data
  })
}

// 获取候诊室统计信息
export function getWaitingStats(waitingRoomId) {
  return request({
    url: `/admin/waiting/stats/${waitingRoomId}`,
    method: 'get'
  })
}

// ============================================
// 4. Schedule API
// ============================================

// 获取排班列表
export function getSchedules(params) {
  return request({
    url: '/admin/schedules',
    method: 'get',
    params
  })
}

// 新增排班
export function createSchedule(data) {
  return request({
    url: '/admin/schedules',
    method: 'post',
    data
  })
}

// 修改排班
export function updateSchedule(scheduleId, data) {
  return request({
    url: `/admin/schedules/${scheduleId}`,
    method: 'put',
    data
  })
}

// 切换排班状态
export function toggleScheduleStatus(scheduleId) {
  return request({
    url: `/admin/schedules/${scheduleId}/toggle-status`,
    method: 'post'
  })
}

// 删除排班
export function deleteSchedule(scheduleId) {
  return request({
    url: `/admin/schedules/${scheduleId}`,
    method: 'delete'
  })
}

// ============================================
// 5. 辅助数据API
// ============================================

// 获取患者列表
export function getPatients() {
  return request({
    url: '/admin/patients',
    method: 'get'
  })
}

// 获取可用排班列表
export function getAvailableSchedules(params) {
  return request({
    url: '/admin/schedules/available',
    method: 'get',
    params
  })
}

// 获取候诊室列表
export function getWaitingRooms() {
  return request({
    url: '/admin/waiting-rooms',
    method: 'get'
  })
}

// 获取科室列表
export function getDepartments() {
  return request({
    url: '/admin/departments',
    method: 'get'
  })
}

// 获取医生列表
export function getDoctors(params) {
  return request({
    url: '/admin/doctors',
    method: 'get',
    params
  })
}

// 获取诊室列表
export function getConsultationRooms() {
  return request({
    url: '/admin/consultation-rooms',
    method: 'get'
  })
}
```

---

## 🎯 在 Vue 组件中使用

### Dashboard.vue 示例

```vue
<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats, getWaitingRoomsStatus, getTodaySchedules } from '@/api/admin'

// 统计数据
const stats = ref({
  todayRegistrations: 0,
  waitingPatients: 0,
  completedToday: 0,
  onDutyDoctors: 0
})

// 候诊室数据
const waitingRooms = ref([])

// 今日排班数据
const todaySchedules = ref([])

// 获取统计数据
const fetchStats = async () => {
  try {
    const data = await getDashboardStats()
    stats.value = data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 获取候诊室数据
const fetchWaitingRooms = async () => {
  try {
    const data = await getWaitingRoomsStatus()
    waitingRooms.value = data
  } catch (error) {
    console.error('获取候诊室数据失败:', error)
  }
}

// 获取今日排班
const fetchTodaySchedules = async () => {
  try {
    const data = await getTodaySchedules()
    todaySchedules.value = data
  } catch (error) {
    console.error('获取今日排班失败:', error)
  }
}

onMounted(() => {
  fetchStats()
  fetchWaitingRooms()
  fetchTodaySchedules()
})
</script>
```

---

### Registration.vue 示例

```vue
<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getRegistrations,
  createRegistration,
  updateRegistration,
  cancelRegistration,
  getPatients,
  getAvailableSchedules,
  getWaitingRooms
} from '@/api/admin'

// 搜索表单
const searchForm = reactive({
  patientName: '',
  status: '',
  date: ''
})

// 挂号列表
const registrationList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 获取挂号列表
const fetchRegistrationList = async () => {
  try {
    const params = {
      patientName: searchForm.patientName,
      status: searchForm.status,
      date: searchForm.date ? formatDate(searchForm.date) : '',
      page: currentPage.value,
      pageSize: pageSize.value
    }
    
    const data = await getRegistrations(params)
    registrationList.value = data.list
    total.value = data.total
  } catch (error) {
    console.error('获取挂号列表失败:', error)
  }
}

// 新增挂号
const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    
    if (registrationForm.reg_id) {
      // 修改
      await updateRegistration(registrationForm.reg_id, {
        schedule_id: registrationForm.schedule_id,
        waiting_room_id: registrationForm.waiting_room_id
      })
      ElMessage.success('修改成功')
    } else {
      // 新增
      await createRegistration({
        patient_id: registrationForm.patient_id,
        schedule_id: registrationForm.schedule_id,
        waiting_room_id: registrationForm.waiting_room_id
      })
      ElMessage.success('新增成功')
    }
    
    dialogVisible.value = false
    fetchRegistrationList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

// 退号
const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要为患者 ${row.patient_name} 退号吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await cancelRegistration(row.reg_id)
    ElMessage.success('退号成功')
    fetchRegistrationList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('退号失败:', error)
    }
  }
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

onMounted(() => {
  fetchRegistrationList()
})
</script>
```

---

### Waiting.vue 示例

```vue
<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getWaitingRooms,
  getWaitingQueue,
  callPatient,
  skipPatient,
  confirmEnter,
  getWaitingStats
} from '@/api/admin'

// 候诊室列表
const waitingRooms = ref([])
const selectedRoom = ref(null)

// 候诊队列
const waitingQueue = ref([])

// 当前呼叫
const currentCall = ref(null)

// 统计数据
const stats = ref({
  waitingCount: 0,
  avgWaitTime: 0,
  completedToday: 0,
  skippedCount: 0
})

// 获取候诊室列表
const fetchWaitingRooms = async () => {
  try {
    const data = await getWaitingRooms()
    waitingRooms.value = data
    if (data.length > 0) {
      selectedRoom.value = data[0].waiting_room_id
      fetchWaitingQueue()
      fetchStats()
    }
  } catch (error) {
    console.error('获取候诊室列表失败:', error)
  }
}

// 获取候诊队列
const fetchWaitingQueue = async () => {
  if (!selectedRoom.value) return
  
  try {
    const data = await getWaitingQueue(selectedRoom.value)
    waitingQueue.value = data
  } catch (error) {
    console.error('获取候诊队列失败:', error)
  }
}

// 获取统计信息
const fetchStats = async () => {
  if (!selectedRoom.value) return
  
  try {
    const data = await getWaitingStats(selectedRoom.value)
    stats.value = data
  } catch (error) {
    console.error('获取统计信息失败:', error)
  }
}

// 呼叫患者
const handleCall = async (row) => {
  try {
    await callPatient({
      reg_id: row.reg_id
    })
    
    currentCall.value = row
    ElMessage.success(`正在呼叫 ${row.queue_number} ${row.patient_name}`)
    
    // 刷新队列
    fetchWaitingQueue()
    fetchStats()
  } catch (error) {
    console.error('呼叫失败:', error)
  }
}

// 过号
const handleSkip = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要将 ${row.queue_number} ${row.patient_name} 标记为过号吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await skipPatient({
      reg_id: row.reg_id
    })
    
    ElMessage.warning('已标记为过号')
    currentCall.value = null
    
    // 刷新队列
    fetchWaitingQueue()
    fetchStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('过号失败:', error)
    }
  }
}

// 确认进入
const handleConfirmEnter = async () => {
  if (!currentCall.value) {
    ElMessage.warning('请先呼叫患者')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确认患者 ${currentCall.value.patient_name} 已进入诊室？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    })
    
    await confirmEnter({
      reg_id: currentCall.value.reg_id
    })
    
    ElMessage.success('患者已进入诊室')
    currentCall.value = null
    
    // 刷新队列
    fetchWaitingQueue()
    fetchStats()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('确认进入失败:', error)
    }
  }
}

onMounted(() => {
  fetchWaitingRooms()
})
</script>
```

---

### Schedule.vue 示例

```vue
<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getSchedules,
  createSchedule,
  updateSchedule,
  toggleScheduleStatus,
  deleteSchedule,
  getDepartments,
  getDoctors,
  getConsultationRooms
} from '@/api/admin'

// 搜索表单
const searchForm = reactive({
  date: '',
  dept_id: ''
})

// 排班列表
const scheduleList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 获取排班列表
const fetchScheduleList = async () => {
  try {
    const params = {
      date: searchForm.date ? formatDate(searchForm.date) : '',
      dept_id: searchForm.dept_id,
      page: currentPage.value,
      pageSize: pageSize.value
    }
    
    const data = await getSchedules(params)
    scheduleList.value = data.list
    total.value = data.total
  } catch (error) {
    console.error('获取排班列表失败:', error)
  }
}

// 新增排班
const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    
    const data = {
      dept_id: scheduleForm.dept_id,
      doctor_id: scheduleForm.doctor_id,
      room_id: scheduleForm.room_id,
      work_date: formatDate(scheduleForm.work_date),
      shift_type: scheduleForm.shift_type,
      total_quota: scheduleForm.total_quota
    }
    
    if (scheduleForm.schedule_id) {
      // 修改
      await updateSchedule(scheduleForm.schedule_id, data)
      ElMessage.success('修改成功')
    } else {
      // 新增
      await createSchedule(data)
      ElMessage.success('新增成功')
    }
    
    dialogVisible.value = false
    fetchScheduleList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

// 切换状态
const handleToggleStatus = async (row) => {
  try {
    const action = row.status === 1 ? '停诊' : '启用'
    await ElMessageBox.confirm(`确定要${action}该排班吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await toggleScheduleStatus(row.schedule_id)
    ElMessage.success(`${action}成功`)
    fetchScheduleList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('切换状态失败:', error)
    }
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该排班吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deleteSchedule(row.schedule_id)
    ElMessage.success('删除成功')
    fetchScheduleList()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
    }
  }
}

// 格式化日期
const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  const year = d.getFullYear()
  const month = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

onMounted(() => {
  fetchScheduleList()
})
</script>
```

---

## 🎨 完整的项目结构

```
client/
├── src/
│   ├── api/
│   │   ├── request.js       # axios配置
│   │   └── admin.js         # admin API接口
│   ├── views/
│   │   └── Admin/
│   │       ├── Dashboard.vue
│   │       ├── Registration.vue
│   │       ├── Waiting.vue
│   │       └── Schedule.vue
│   └── main.js
```

---

## ✅ 测试步骤

1. **启动后端服务**
```bash
cd server
python run.py
```

2. **启动前端服务**
```bash
cd client
npm run dev
```

3. **访问管理系统**
```
http://localhost:5173/admin/dashboard
```

---

## 🐛 常见问题

### 1. CORS跨域问题

如果遇到跨域错误，确保后端已启用CORS：

```python
# server/app/LoginTo.vue
from flask_cors import CORS
CORS(app)
```

### 2. 连接被拒绝

确保后端服务正在运行：
```bash
cd server
python run.py
```

### 3. 数据库连接失败

检查 `server/config.py` 中的数据库配置：
```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:your_password@localhost:3306/hospital_system'
```

---

**开发者**: 洪澍雨 (Hong Shuyu)  
**开发日期**: 2026-01-20

