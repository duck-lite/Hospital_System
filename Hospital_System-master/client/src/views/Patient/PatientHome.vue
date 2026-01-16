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
          <span class="user-name">{{ userId }}，你好</span>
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
import { OfficeBuilding, UserFilled, Clock, BellFilled, Fries, ColdDrink, Sugar, Memo } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useRoute } from 'vue-router'
const route = useRoute()
const userId = route.query.userId 
// --- 数据预留区 (对接 Flask 后端) ---

// 1. 科室列表数据
const departments = ref([
  { id: 1, name: '内科', icon: 'Memo', available: 12, waiting: 5, color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
  { id: 2, name: '外科', icon: 'Sugar', available: 8, waiting: 12, color: 'linear-gradient(135deg, #2af598 0%, #009efd 100%)' },
  { id: 3, name: '儿科', icon: 'ColdDrink', available: 20, waiting: 3, color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' },
  { id: 4, name: '眼科', icon: 'Fries', available: 15, waiting: 8, color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' },
])

// 2. 当前用户挂号信息
const currentReg = reactive({
  dept: '',
  myNumber: null,
  callingNumber: null,
  remaining: null,
  roomNo: null
})

const isCalled = ref(false)
const callDialogVisible = ref(false)
const totalRooms = ref(24)

// --- 计算属性 ---
const queuePercentage = computed(() => {
  if (!currentReg.myNumber) return 0
  const total = currentReg.myNumber
  const current = currentReg.callingNumber
  return Math.min(Math.round((current / total) * 100), 100)
})

// --- 函数预留区 ---

// 获取科室排队信息
const fetchHospitalData = async () => {
  console.log('正在从 Flask 获取最新排队数据...')
  // axios.get('/api/departments').then(...)
}

// 执行挂号
const confirmRegister = (dept) => {
  ElMessageBox.confirm(`确定要挂号 ${dept.name} 吗？`, '挂号确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'info'
  }).then(() => {
    // 模拟 Flask 接口返回
    currentReg.dept = dept.name
    currentReg.myNumber = 105
    currentReg.callingNumber = 98
    currentReg.remaining = 7
    ElMessage.success('挂号成功！请在候诊区等待叫号')
  })
}

// 模拟叫号通知 (实际应由 WebSocket 或长轮询触发)
const simulateCalling = () => {
  setTimeout(() => {
    if (currentReg.dept) {
      currentReg.callingNumber = 105
      currentReg.remaining = 0
      currentReg.roomNo = '302'
      isCalled.value = true
      callDialogVisible.value = true
    }
  }, 10000)
}

onMounted(() => {
  fetchHospitalData()
  simulateCalling()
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
</style>