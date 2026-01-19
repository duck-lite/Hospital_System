<template>
    <div class="triage-container">
        <h2 class="page-title">🔔 分诊叫号</h2>

        <el-row :gutter="20">
            <!-- 左侧：叫号控制台 -->
            <el-col :span="10">
                <el-card class="control-card">
                    <template #header>
                        <div class="card-header">
                            <span>🎯 叫号控制台</span>
                        </div>
                    </template>

                    <!-- 诊室选择 -->
                    <el-form label-width="80px">
                        <el-form-item label="选择诊室">
                            <el-select v-model="selectedRoom" placeholder="请选择诊室" @change="handleRoomChange"
                                style="width: 100%">
                                <el-option v-for="room in roomList" :key="room.room_id" :label="room.room_number"
                                    :value="room.room_id" />
                            </el-select>
                        </el-form-item>

                        <el-form-item label="当前医生" v-if="currentDoctor">
                            <el-tag type="success" size="large">{{ currentDoctor }}</el-tag>
                        </el-form-item>

                        <el-form-item label="候诊人数">
                            <el-tag type="warning" size="large">{{ waitingCount }} 人</el-tag>
                        </el-form-item>
                    </el-form>

                    <el-divider />

                    <!-- 当前叫号 -->
                    <div class="current-call-section">
                        <h3>当前叫号</h3>
                        <div class="call-display" v-if="currentCall">
                            <div class="call-number">{{ currentCall.queue_number }}</div>
                            <div class="call-patient">{{ currentCall.patient_name }}</div>
                            <el-button type="success" size="large" @click="handleConfirm" class="action-btn">
                                <el-icon>
                                    <Check />
                                </el-icon>
                                确认就诊
                            </el-button>
                            <el-button type="warning" size="large" @click="handleSkip" class="action-btn">
                                <el-icon>
                                    <Close />
                                </el-icon>
                                过号
                            </el-button>
                        </div>
                        <el-empty v-else description="暂无叫号" />
                    </div>

                    <el-divider />

                    <!-- 叫号按钮 -->
                    <el-button type="primary" size="large" @click="handleCallNext" :disabled="waitingCount === 0"
                        class="call-btn">
                        <el-icon>
                            <Bell />
                        </el-icon>
                        呼叫下一位
                    </el-button>
                </el-card>
            </el-col>

            <!-- 右侧：候诊队列和大屏显示 -->
            <el-col :span="14">
                <!-- 大屏显示 -->
                <el-card class="screen-card">
                    <template #header>
                        <div class="card-header">
                            <span>📺 大屏显示</span>
                        </div>
                    </template>

                    <div class="screen-display">
                        <div class="screen-header">
                            <h2>{{ currentRoomName }}</h2>
                            <div class="time">{{ currentTime }}</div>
                        </div>

                        <div class="screen-content">
                            <div class="current-section">
                                <div class="label">正在就诊</div>
                                <div class="number" v-if="currentCall">{{ currentCall.queue_number }}</div>
                                <div class="empty" v-else>-</div>
                            </div>

                            <div class="waiting-section">
                                <div class="label">候诊列表</div>
                                <div class="waiting-list">
                                    <div v-for="(item, index) in displayQueue" :key="index" class="waiting-item">
                                        {{ item.queue_number }}
                                    </div>
                                    <div v-if="displayQueue.length === 0" class="empty">暂无候诊</div>
                                </div>
                            </div>
                        </div>
                    </div>
                </el-card>

                <!-- 候诊队列详情 -->
                <el-card class="queue-card">
                    <template #header>
                        <div class="card-header">
                            <span>📋 候诊队列详情</span>
                            <el-button type="primary" size="small" @click="refreshQueue">
                                <el-icon>
                                    <Refresh />
                                </el-icon>
                                刷新
                            </el-button>
                        </div>
                    </template>

                    <el-table :data="waitingQueue" style="width: 100%" max-height="300">
                        <el-table-column prop="queue_number" label="排队号" width="100" />
                        <el-table-column prop="patient_name" label="患者" width="120" />
                        <el-table-column prop="reg_time" label="挂号时间" width="160" />
                        <el-table-column prop="wait_time" label="等待时长">
                            <template #default="scope">
                                {{ scope.row.wait_time }} 分钟
                            </template>
                        </el-table-column>
                    </el-table>
                </el-card>
            </el-col>
        </el-row>
    </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Bell, Check, Close, Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// 诊室列表
const roomList = ref([])
const selectedRoom = ref(null)
const currentDoctor = ref('')
const currentRoomName = ref('')

// 候诊队列
const waitingQueue = ref([])
const currentCall = ref(null)

// 当前时间
const currentTime = ref('')

// 候诊人数
const waitingCount = computed(() => waitingQueue.value.length)

// 大屏显示队列（前5个）
const displayQueue = computed(() => waitingQueue.value.slice(0, 5))

// 获取诊室列表
const fetchRoomList = () => {
    roomList.value = [
        { room_id: 1, room_number: '301室' },
        { room_id: 2, room_number: '405室' },
        { room_id: 3, room_number: '302室' }
    ]
    if (roomList.value.length > 0) {
        selectedRoom.value = roomList.value[0].room_id
        handleRoomChange()
    }
}

// 获取候诊队列
const fetchWaitingQueue = () => {
    // 模拟数据
    waitingQueue.value = [
        {
            queue_number: 'A001',
            patient_name: '张三',
            reg_time: '2026-01-15 08:30:00',
            wait_time: 15
        },
        {
            queue_number: 'A002',
            patient_name: '李四',
            reg_time: '2026-01-15 08:45:00',
            wait_time: 10
        },
        {
            queue_number: 'A003',
            patient_name: '王五',
            reg_time: '2026-01-15 09:00:00',
            wait_time: 5
        }
    ]
}

// 诊室切换
const handleRoomChange = () => {
    const room = roomList.value.find(r => r.room_id === selectedRoom.value)
    currentRoomName.value = room ? room.room_number : ''
    currentDoctor.value = '徐医生'
    fetchWaitingQueue()
}

// 呼叫下一位
const handleCallNext = () => {
    if (waitingQueue.value.length === 0) {
        ElMessage.warning('暂无候诊患者')
        return
    }

    currentCall.value = waitingQueue.value[0]
    ElMessage.success(`正在呼叫 ${currentCall.value.queue_number} ${currentCall.value.patient_name}`)
}

// 确认就诊
const handleConfirm = () => {
    ElMessageBox.confirm(`确认患者 ${currentCall.value.patient_name} 已进入诊室？`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'success'
    }).then(() => {
        waitingQueue.value.shift()
        currentCall.value = null
        ElMessage.success('患者已进入诊室')
    })
}

// 过号
const handleSkip = () => {
    ElMessageBox.confirm(`确定要将 ${currentCall.value.queue_number} ${currentCall.value.patient_name} 标记为过号吗？`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
    }).then(() => {
        waitingQueue.value.shift()
        currentCall.value = null
        ElMessage.warning('已标记为过号')
    })
}

// 刷新队列
const refreshQueue = () => {
    fetchWaitingQueue()
    ElMessage.success('刷新成功')
}

// 更新时间
const updateTime = () => {
    const now = new Date()
    currentTime.value = now.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    })
}

let timer = null
onMounted(() => {
    fetchRoomList()
    updateTime()
    timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
    if (timer) clearInterval(timer)
})
</script>

<style scoped>
.triage-container {
    padding: 20px;
}

.page-title {
    margin: 0 0 20px 0;
    font-size: 24px;
    color: #2c3e50;
}

.control-card,
.screen-card,
.queue-card {
    margin-bottom: 20px;
    border-radius: 8px;
}

.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    font-weight: bold;
}

.current-call-section {
    text-align: center;
}

.current-call-section h3 {
    margin: 0 0 20px 0;
    color: #2c3e50;
}

.call-display {
    padding: 20px;
}

.call-number {
    font-size: 64px;
    font-weight: bold;
    color: #409eff;
    margin-bottom: 10px;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%,
    100% {
        transform: scale(1);
    }

    50% {
        transform: scale(1.05);
    }
}

.call-patient {
    font-size: 24px;
    margin-bottom: 20px;
    color: #606266;
}

.action-btn {
    width: 45%;
    margin: 5px;
}

.call-btn {
    width: 100%;
    height: 60px;
    font-size: 20px;
}

/* 大屏显示样式 */
.screen-display {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 30px;
    border-radius: 8px;
    min-height: 400px;
}

.screen-header {
    text-align: center;
    margin-bottom: 30px;
}

.screen-header h2 {
    margin: 0 0 10px 0;
    font-size: 32px;
}

.screen-header .time {
    font-size: 18px;
    opacity: 0.9;
}

.screen-content {
    display: flex;
    gap: 30px;
}

.current-section,
.waiting-section {
    flex: 1;
    background: rgba(255, 255, 255, 0.1);
    padding: 20px;
    border-radius: 8px;
}

.label {
    font-size: 18px;
    margin-bottom: 15px;
    opacity: 0.9;
}

.number {
    font-size: 72px;
    font-weight: bold;
    text-align: center;
}

.waiting-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.waiting-item {
    background: rgba(255, 255, 255, 0.2);
    padding: 15px;
    border-radius: 4px;
    font-size: 24px;
    text-align: center;
}

.empty {
    text-align: center;
    font-size: 24px;
    opacity: 0.5;
    padding: 20px;
}
</style>

