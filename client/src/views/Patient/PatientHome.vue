<template>
  <div class="patient-layout">
    <el-container class="main-container">
      <el-header class="patient-header">
        <div class="header-left">
          <el-icon class="hospital-logo"><OfficeBuilding /></el-icon>
          <span class="system-name">智慧医疗自助系统</span>
        </div>
        <div class="header-right">
          <el-badge is-dot :hidden="!isCalled">
            <el-avatar :size="32" icon="UserFilled" />
          </el-badge>
          <span class="user-name">{{ userName || userId }}，你好</span>
          <el-button link @click="handleLogout" style="color: white;font-size: 16px;text-shadow: 0 0 4px rgba(0,0,0,0.5);">退出</el-button>
        </div>
      </el-header>

      <el-container class="content-wrapper">
        <!-- 左侧：当前状态 (C字的左边竖线) -->
        <el-aside width="300px" class="status-aside">
          <div class="status-card" :class="{ 'active-status': currentReg.dept }">
            <h3><el-icon><Clock /></el-icon> 我的候诊状态</h3>

            <div v-if="currentReg.dept" class="queue-info">
              <div class="dept-tag">{{ currentReg.dept }}</div>
              <div class="number-display">
                <span class="label">您的号码</span>
                <span class="value">{{ currentReg.myNumber }}</span>
              </div>
              <div class="progress-info">
                <p>当前叫号：<span class="highlight">{{ currentReg.callingNumber }}</span></p>
                <p>剩余等待：<span class="highlight">{{ currentReg.remaining }} 人</span></p>
              </div>
              <el-progress
                :percentage="queuePercentage"
                :format="() => ''"
                :stroke-width="10"
                striped
                striped-flow
              />
              <div class="wait-tip" v-if="currentReg.remaining <= 2">
                请前往 {{ currentReg.dept }} 二级候诊区准备
              </div>
            </div>

            <div v-else class="empty-status">
              <el-empty description="暂无挂号信息" :image-size="60" />
              <p>请在右侧选择科室进行挂号</p>
            </div>
          </div>
        </el-aside>

        <!-- 中间：科室选择 (C字的开口部分) -->
        <el-main class="dept-main">
          <div class="welcome-banner">
            <h2>选择科室进行挂号</h2>
            <p>实时同步全院 {{ totalRooms }} 个诊室排队数据</p>
          </div>

          <el-row :gutter="20">
            <el-col :span="8" v-for="dept in departments" :key="dept.id">
              <el-card class="dept-card" shadow="hover" @click="confirmRegister(dept)">
                <div class="dept-icon" :style="{ background: dept.color }">
                  <el-icon><component :is="dept.icon" /></el-icon>
                </div>
                <div class="dept-detail">
                  <h4>{{ dept.name }}</h4>
                  <p>剩余号源：<span class="count">{{ dept.available }}</span></p>
                  <p>当前等待：<span class="wait">{{ dept.waiting }}人</span></p>
                </div>
                <el-button type="primary" plain round size="small">立即挂号</el-button>
              </el-card>
            </el-col>
          </el-row>
        </el-main>
      </el-container>
    </el-container>

    <!-- 选择排班弹窗 -->
    <el-dialog v-model="scheduleDialogVisible" title="选择医生和时段" width="600px" center>
      <div class="schedule-selection">
        <el-radio-group v-model="selectedScheduleId" class="schedule-list">
          <el-radio 
            v-for="schedule in availableSchedules" 
            :key="schedule.schedule_id" 
            :label="schedule.schedule_id"
            class="schedule-item"
          >
            <div class="schedule-info">
              <div class="doctor-info">
                <span class="doctor-name">{{ schedule.doctor_name }}</span>
                <el-tag size="small" type="info">{{ schedule.title }}</el-tag>
              </div>
              <div class="schedule-detail">
                <span class="shift-time">{{ schedule.shift_type }}</span>
                <span class="quota">剩余号源：<strong>{{ schedule.left_quota }}</strong></span>
              </div>
              <div class="specialty" v-if="schedule.specialty">
                <el-icon><Document /></el-icon>
                <span>{{ schedule.specialty }}</span>
              </div>
            </div>
          </el-radio>
        </el-radio-group>
      </div>
      <template #footer>
        <el-button @click="scheduleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleScheduleConfirm" :disabled="!selectedScheduleId">确认挂号</el-button>
      </template>
    </el-dialog>

    <!-- 叫号通知弹窗 -->
    <el-dialog v-model="callDialogVisible" title="诊室进入通知" width="30%" center>
      <div class="call-notification">
        <el-icon class="call-icon" color="#67C23A"><BellFilled /></el-icon>
        <h3>请 {{ currentReg.myNumber }} 号患者</h3>
        <p>立即前往 <strong>{{ currentReg.dept }} 第 {{ currentReg.roomNo }} 诊室</strong> 就诊</p>
      </div>
      <template #footer>
        <el-button type="success" @click="callDialogVisible = false" binary>收到，立即前往</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { OfficeBuilding, UserFilled, Clock, BellFilled, Fries, ColdDrink, Sugar, Memo, Document } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useRoute, useRouter } from 'vue-router'
import { getDepartments, getWaitingRooms, registerAppointment, getMyRegistrations, getSchedules, getCurrentCalling } from '@/api/patient'

const route = useRoute()
const router = useRouter()
const userId = ref(route.query.userId)
const userName = ref('')

// 科室图标映射
const deptIconMap = {
  '内科': 'Memo',
  '外科': 'Sugar',
  '儿科': 'ColdDrink',
  '眼科': 'Fries',
  '骨科': 'Sugar',
  '皮肤科': 'ColdDrink'
}

// 科室颜色映射
const deptColorMap = [
  'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  'linear-gradient(135deg, #2af598 0%, #009efd 100%)',
  'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
  'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
  'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
  'linear-gradient(135deg, #30cfd0 0%, #330867 100%)'
]

// 1. 科室列表数据
const departments = ref([])

// 2. 当前用户挂号信息
const currentReg = reactive({
  dept: '',
  myNumber: null,
  callingNumber: null,
  remaining: null,
  roomNo: null,
  regId: null,
  waitingRoomId: null  // 添加候诊室ID
})

const isCalled = ref(false)
const callDialogVisible = ref(false)
const scheduleDialogVisible = ref(false)
const availableSchedules = ref([])
const selectedScheduleId = ref(null)
const selectedDept = ref(null)
const totalRooms = ref(24)
const waitingRooms = ref([])
const schedules = ref([])

// --- 计算属性 ---
const queuePercentage = computed(() => {
  if (!currentReg.myNumber) return 0
  const total = parseInt(currentReg.myNumber.replace(/\D/g, ''))
  const current = parseInt((currentReg.callingNumber || '0').replace(/\D/g, ''))
  return Math.min(Math.round((current / total) * 100), 100)
})

// --- 函数区 ---

// 获取科室排队信息
const fetchHospitalData = async () => {
  try {
    console.log('正在从后端获取科室数据...')
    const response = await getDepartments()
    
    if (response.data) {
      departments.value = response.data.map((dept, index) => ({
        id: dept.dept_id,
        name: dept.dept_name,
        icon: deptIconMap[dept.dept_name] || 'Memo',
        available: dept.available,
        waiting: dept.waiting,
        color: deptColorMap[index % deptColorMap.length],
        description: dept.description
      }))
      console.log('科室数据加载成功:', departments.value)
    }
  } catch (error) {
    console.error('获取科室数据失败:', error)
    ElMessage.error('获取科室数据失败')
  }
}

// 获取候诊室列表
const fetchWaitingRooms = async () => {
  try {
    const response = await getWaitingRooms()
    if (response.data) {
      waitingRooms.value = response.data
    }
  } catch (error) {
    console.error('获取候诊室失败:', error)
  }
}

// 获取当前挂号状态
const fetchCurrentRegistration = async () => {
  if (!userId.value) return
  
  try {
    const response = await getMyRegistrations(userId.value)
    if (response.data && response.data.length > 0) {
      // 只获取状态为"待诊"或"就诊中"的挂号（排除"已完成"）
      const activeReg = response.data.find(r => r.status === '待诊' || r.status === '就诊中')
      
      if (activeReg) {
        currentReg.dept = activeReg.dept_name
        currentReg.myNumber = activeReg.queue_number
        currentReg.regId = activeReg.reg_id
        currentReg.waitingRoomId = activeReg.waiting_room_id || waitingRooms.value[0]?.waiting_room_id
        
        // 从后端获取当前叫号信息
        if (currentReg.waitingRoomId) {
          await fetchCurrentCalling()
        }
      } else {
        // 如果没有活跃的挂号，清空显示
        clearCurrentReg()
      }
    } else {
      // 如果没有任何挂号记录，清空显示
      clearCurrentReg()
    }
  } catch (error) {
    console.error('获取挂号状态失败:', error)
  }
}

// 获取当前叫号信息
const fetchCurrentCalling = async () => {
  if (!currentReg.waitingRoomId) return
  
  try {
    const response = await getCurrentCalling(currentReg.waitingRoomId)
    if (response.data) {
      currentReg.callingNumber = response.data.current_calling || '暂无'
      
      // 计算剩余等待人数
      if (currentReg.myNumber && response.data.current_calling) {
        const myNum = parseInt(currentReg.myNumber.replace(/\D/g, ''))
        const callingNum = parseInt(response.data.current_calling.replace(/\D/g, ''))
        currentReg.remaining = Math.max(0, myNum - callingNum)
      } else {
        currentReg.remaining = response.data.waiting_count || 0
      }
    }
  } catch (error) {
    console.error('获取当前叫号失败:', error)
    currentReg.callingNumber = '暂无'
    currentReg.remaining = 0
  }
}

// 清空当前挂号信息
const clearCurrentReg = () => {
  currentReg.dept = ''
  currentReg.myNumber = null
  currentReg.callingNumber = null
  currentReg.remaining = null
  currentReg.regId = null
  currentReg.waitingRoomId = null
}

// 执行挂号
const confirmRegister = async (dept) => {
  if (!userId.value) {
    ElMessage.error('请先登录')
    return
  }

  try {
    // 先获取该科室的排班信息
    const scheduleResponse = await getSchedules('', dept.id)
    
    if (!scheduleResponse.data || scheduleResponse.data.length === 0) {
      ElMessage.warning('该科室今日暂无排班')
      return
    }

    const filteredSchedules = scheduleResponse.data.filter(s => s.left_quota > 0)
    
    if (filteredSchedules.length === 0) {
      ElMessage.warning('该科室今日号源已满')
      return
    }

    // 保存可用排班和选中的科室
    availableSchedules.value = filteredSchedules
    selectedDept.value = dept
    selectedScheduleId.value = null
    
    // 显示选择排班的弹窗
    scheduleDialogVisible.value = true

  } catch (error) {
    console.error('获取排班失败:', error)
    ElMessage.error('获取排班信息失败')
  }
}

// 确认选择的排班并挂号
const handleScheduleConfirm = async () => {
  if (!selectedScheduleId.value) {
    ElMessage.warning('请选择一个排班')
    return
  }

  try {
    // 获取候诊室列表
    if (waitingRooms.value.length === 0) {
      await fetchWaitingRooms()
    }
    
    if (waitingRooms.value.length === 0) {
      ElMessage.error('暂无可用候诊室')
      return
    }

    // 根据科室名称匹配候诊室
    // 查找选中的排班信息
    const selectedSchedule = availableSchedules.value.find(s => s.schedule_id === selectedScheduleId.value)
    
    if (!selectedSchedule) {
      ElMessage.error('未找到排班信息')
      return
    }
    
    // 根据科室名称匹配候诊室
    // 例如：内科 -> 内科候诊厅，放射科 -> 放射科候诊厅
    let waitingRoomId = null
    const deptName = selectedSchedule.dept_name
    
    // 尝试精确匹配（候诊室名称包含科室名称）
    const matchedRoom = waitingRooms.value.find(room => 
      room.room_name.includes(deptName)
    )
    
    if (matchedRoom) {
      waitingRoomId = matchedRoom.waiting_room_id
    } else {
      // 如果没有匹配的候诊室，使用默认候诊室（第一个）
      waitingRoomId = waitingRooms.value[0].waiting_room_id
      console.warn(`未找到科室 ${deptName} 对应的候诊室，使用默认候诊室`)
    }

    // 调用挂号API
    const response = await registerAppointment(
      userId.value,
      selectedScheduleId.value,
      waitingRoomId
    )

    if (response.data) {
      ElMessage.success('挂号成功！请在候诊区等待叫号')
      
      // 关闭弹窗
      scheduleDialogVisible.value = false
      
      // 更新当前挂号信息
      currentReg.dept = selectedDept.value.name
      currentReg.myNumber = response.data.queue_number
      currentReg.regId = response.data.reg_id
      currentReg.waitingRoomId = waitingRoomId
      
      // 获取当前叫号信息
      await fetchCurrentCalling()

      // 刷新科室数据
      await fetchHospitalData()
    }
  } catch (error) {
    console.error('挂号失败:', error)
    if (error.response && error.response.data) {
      ElMessage.error(error.response.data.error || '挂号失败')
    } else {
      ElMessage.error('挂号失败，请稍后重试')
    }
  }
}

// 退出登录
const handleLogout = () => {
  ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(() => {
    localStorage.removeItem('userInfo')
    router.push('/login')
  })
}

// 模拟叫号通知 (实际应由 WebSocket 或长轮询触发)
const simulateCalling = () => {
  // 这里可以实现轮询或WebSocket来获取叫号信息
  // 暂时注释掉模拟代码
  /*
  setTimeout(() => {
    if (currentReg.dept) {
      currentReg.callingNumber = currentReg.myNumber
      currentReg.remaining = 0
      currentReg.roomNo = '302'
      isCalled.value = true
      callDialogVisible.value = true
    }
  }, 10000)
  */
}

onMounted(async () => {
  // 从localStorage获取用户信息
  const userInfo = localStorage.getItem('userInfo')
  if (userInfo) {
    const user = JSON.parse(userInfo)
    userId.value = user.user_id
    userName.value = user.name
  }

  await fetchHospitalData()
  await fetchWaitingRooms()
  await fetchCurrentRegistration()
  simulateCalling()
  
  // 定时刷新当前叫号信息（每10秒）
  setInterval(() => {
    if (currentReg.waitingRoomId) {
      fetchCurrentCalling()
    }
  }, 10000)
})
</script>

<style scoped>
.patient-layout {
  min-height: 100vh;
  background-color: #f3f9fd;
  display: flex;
  flex-direction: column;
}

/* 顶部导航：使用亮蓝色渐变 */
.patient-header {
  background: linear-gradient(90deg, #3a7bd5 0%, #00d2ff 100%);
  color: white;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.system-name {
  font-size: 20px;
  font-weight: bold;
  letter-spacing: 1px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

/* C字型布局左侧：状态栏 */
.status-aside {
  padding: 20px;
  background: white;
  border-right: 1px solid #e0e6ed;
}

.status-card {
  height: 100%;
  border-radius: 12px;
  background: #f8fafc;
  padding: 20px;
  border: 1px dashed #cbd5e1;
}

.active-status {
  background: white;
  border: 1px solid #3a7bd5;
  box-shadow: 0 4px 12px rgba(58, 123, 213, 0.1);
}

.dept-tag {
  display: inline-block;
  padding: 4px 12px;
  background: #3a7bd5;
  color: white;
  border-radius: 20px;
  font-size: 14px;
  margin-bottom: 15px;
}

.number-display {
  text-align: center;
  margin: 20px 0;
}

.number-display .value {
  display: block;
  font-size: 48px;
  font-weight: bold;
  color: #3a7bd5;
}

.highlight {
  color: #67C23A;
  font-weight: bold;
  font-size: 18px;
}

/* 中间主区 */
.dept-main {
  padding: 15px 30px;
}

.welcome-banner {
  margin-bottom: 30px;
}

.welcome-banner h2 {
  color: #2c3e50;
  margin-bottom: 8px;
}

.dept-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: transform 0.3s;
  border-radius: 12px;
  text-align: center;
}

.dept-card:hover {
  transform: translateY(-5px);
}

.dept-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  margin: 0 auto 15px;
  display: flex;
  justify-content: center;
  align-items: center;
  color: white;
  font-size: 24px;
}

.dept-detail h4 {
  font-size: 18px;
  margin-bottom: 10px;
}

.dept-detail p {
  font-size: 13px;
  color: #666;
  margin: 5px 0;
}

.count { color: #3a7bd5; font-weight: bold; }
.wait { color: #f56c6c; font-weight: bold; }

/* 叫号弹窗 */
.call-notification {
  text-align: center;
  padding: 20px;
}

.call-icon {
  font-size: 60px;
  margin-bottom: 20px;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.2); opacity: 0.7; }
  100% { transform: scale(1); opacity: 1; }
}

.wait-tip {
  margin-top: 15px;
  padding: 10px;
  background: #f0f9eb;
  color: #67c23a;
  border-radius: 4px;
  font-size: 12px;
  text-align: center;
}

/* 排班选择弹窗 */
.schedule-selection {
  max-height: 400px;
  overflow-y: auto;
}

.schedule-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.schedule-item {
  width: 100%;
  padding: 16px;
  border: 1px solid #e0e6ed;
  border-radius: 8px;
  transition: all 0.3s;
  margin-right: 0 !important;
}

.schedule-item:hover {
  border-color: #3a7bd5;
  background: #f8fafc;
}

.schedule-item.is-checked {
  border-color: #3a7bd5;
  background: #e6f0ff;
}

.schedule-info {
  width: 100%;
  margin-left: 8px;
}

.doctor-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.doctor-name {
  font-size: 16px;
  font-weight: bold;
  color: #2c3e50;
}

.schedule-detail {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 6px;
  font-size: 14px;
  color: #666;
}

.shift-time {
  color: #3a7bd5;
  font-weight: 500;
}

.quota strong {
  color: #67c23a;
  font-size: 16px;
}

.specialty {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #999;
  margin-top: 4px;
}
</style>