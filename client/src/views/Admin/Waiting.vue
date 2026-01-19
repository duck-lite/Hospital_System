<template>
    <div class="waiting-container">
        <h2 class="page-title">⏰ 候诊管理</h2>

        <!-- 候诊室选择 -->
        <el-card class="operation-card">
            <el-row :gutter="20" align="middle">
                <el-col :span="6">
                    <el-select v-model="selectedRoom" placeholder="选择候诊室" @change="handleRoomChange"
                        style="width: 100%">
                        <el-option v-for="room in waitingRooms" :key="room.waiting_room_id" :label="room.room_name"
                            :value="room.waiting_room_id" />
                    </el-select>
                </el-col>
                <el-col :span="18">
                    <el-tag type="info" size="large" v-if="currentRoom">
                        {{ currentRoom.room_name }} - {{ currentRoom.location }} (容量: {{ currentRoom.current_count }}/{{
                            currentRoom.max_capacity }})
                    </el-tag>
                </el-col>
            </el-row>
        </el-card>

        <!-- 候诊队列 -->
        <el-row :gutter="20">
            <el-col :span="16">
                <el-card class="queue-card">
                    <template #header>
                        <div class="card-header">
                            <span>📋 候诊队列</span>
                            <el-button type="primary" size="small" @click="refreshQueue">
                                <el-icon>
                                    <Refresh />
                                </el-icon>
                                刷新
                            </el-button>
                        </div>
                    </template>

                    <el-table :data="waitingQueue" style="width: 100%" :row-class-name="tableRowClassName">
                        <el-table-column prop="queue_number" label="排队号" width="100">
                            <template #default="scope">
                                <el-tag size="large" :type="scope.$index === 0 ? 'danger' : 'warning'">
                                    {{ scope.row.queue_number }}
                                </el-tag>
                            </template>
                        </el-table-column>
                        <el-table-column prop="patient_name" label="患者姓名" width="120" />
                        <el-table-column prop="doctor_name" label="就诊医生" width="120" />
                        <el-table-column prop="room_number" label="诊室" width="100" />
                        <el-table-column prop="reg_time" label="挂号时间" width="160" />
                        <el-table-column prop="wait_time" label="等待时长" width="100">
                            <template #default="scope">
                                <span :style="{ color: getWaitTimeColor(scope.row.wait_time) }">
                                    {{ scope.row.wait_time }} 分钟
                                </span>
                            </template>
                        </el-table-column>
                        <el-table-column label="操作" fixed="right">
                            <template #default="scope">
                                <el-button size="small" type="success" @click="handleCall(scope.row)"
                                    :disabled="scope.$index !== 0">
                                    呼叫
                                </el-button>
                                <el-button size="small" type="warning" @click="handleSkip(scope.row)"
                                    :disabled="scope.$index !== 0">
                                    过号
                                </el-button>
                            </template>
                        </el-table-column>
                    </el-table>
                </el-card>
            </el-col>

            <el-col :span="8">
                <!-- 当前呼叫 -->
                <el-card class="call-card">
                    <template #header>
                        <div class="card-header">
                            <span>📢 当前呼叫</span>
                        </div>
                    </template>

                    <div class="call-display" v-if="currentCall">
                        <div class="call-number">{{ currentCall.queue_number }}</div>
                        <div class="call-info">
                            <p><strong>患者：</strong>{{ currentCall.patient_name }}</p>
                            <p><strong>医生：</strong>{{ currentCall.doctor_name }}</p>
                            <p><strong>诊室：</strong>{{ currentCall.room_number }}</p>
                        </div>
                        <el-button type="primary" size="large" @click="handleConfirmEnter" class="enter-btn">
                            确认进入
                        </el-button>
                    </div>
                    <el-empty v-else description="暂无呼叫" />
                </el-card>

                <!-- 统计信息 -->
                <el-card class="stats-card">
                    <template #header>
                        <div class="card-header">
                            <span>📊 统计信息</span>
                        </div>
                    </template>

                    <div class="stat-item">
                        <span class="stat-label">候诊人数：</span>
                        <span class="stat-value">{{ waitingQueue.length }}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">平均等待：</span>
                        <span class="stat-value">{{ avgWaitTime }} 分钟</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">今日已完成：</span>
                        <span class="stat-value">{{ completedToday }}</span>
                    </div>
                    <div class="stat-item">
                        <span class="stat-label">过号人数：</span>
                        <span class="stat-value">{{ skippedCount }}</span>
                    </div>
                </el-card>
            </el-col>
        </el-row>
    </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// 候诊室列表
const waitingRooms = ref([])
const selectedRoom = ref(null)
const currentRoom = computed(() => {
    return waitingRooms.value.find(r => r.waiting_room_id === selectedRoom.value)
})

// 候诊队列
const waitingQueue = ref([])

// 当前呼叫
const currentCall = ref(null)

// 统计数据
const completedToday = ref(0)
const skippedCount = ref(0)

// 平均等待时间
const avgWaitTime = computed(() => {
    if (waitingQueue.value.length === 0) return 0
    const total = waitingQueue.value.reduce((sum, item) => sum + item.wait_time, 0)
    return Math.round(total / waitingQueue.value.length)
})

// 获取候诊室列表
const fetchWaitingRooms = () => {
    waitingRooms.value = [
        { waiting_room_id: 1, room_name: '放射科候诊厅', location: '门诊楼1F东侧', current_count: 8, max_capacity: 50 },
        { waiting_room_id: 2, room_name: '内科候诊厅', location: '门诊楼3F北侧', current_count: 4, max_capacity: 200 }
    ]
    if (waitingRooms.value.length > 0) {
        selectedRoom.value = waitingRooms.value[0].waiting_room_id
        fetchWaitingQueue()
    }
}

// 获取候诊队列
const fetchWaitingQueue = () => {
    // 模拟数据
    waitingQueue.value = [
        {
            queue_number: 'A001',
            patient_name: '张三',
            doctor_name: '徐医生',
            room_number: '405室',
            reg_time: '2026-01-15 08:30:00',
            wait_time: 15
        },
        {
            queue_number: 'A002',
            patient_name: '李四',
            doctor_name: '徐医生',
            room_number: '405室',
            reg_time: '2026-01-15 08:45:00',
            wait_time: 10
        },
        {
            queue_number: 'A003',
            patient_name: '王五',
            doctor_name: '徐医生',
            room_number: '405室',
            reg_time: '2026-01-15 09:00:00',
            wait_time: 5
        }
    ]
}

// 候诊室切换
const handleRoomChange = () => {
    fetchWaitingQueue()
}

// 刷新队列
const refreshQueue = () => {
    fetchWaitingQueue()
    ElMessage.success('刷新成功')
}

// 呼叫患者
const handleCall = (row) => {
    currentCall.value = row
    ElMessage.success(`正在呼叫 ${row.queue_number} ${row.patient_name}`)
}

// 过号
const handleSkip = (row) => {
    ElMessageBox.confirm(`确定要将 ${row.queue_number} ${row.patient_name} 标记为过号吗？`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
    }).then(() => {
        skippedCount.value++
        waitingQueue.value.shift()
        currentCall.value = null
        ElMessage.warning('已标记为过号')
    })
}

// 确认进入
const handleConfirmEnter = () => {
    ElMessageBox.confirm(`确认患者 ${currentCall.value.patient_name} 已进入诊室？`, '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'success'
    }).then(() => {
        completedToday.value++
        waitingQueue.value.shift()
        currentCall.value = null
        ElMessage.success('患者已进入诊室')
    })
}

// 表格行样式
const tableRowClassName = ({ rowIndex }) => {
    if (rowIndex === 0) return 'current-row'
    return ''
}

// 等待时长颜色
const getWaitTimeColor = (time) => {
    if (time < 10) return '#67c23a'
    if (time < 30) return '#e6a23c'
    return '#f56c6c'
}

onMounted(() => {
    fetchWaitingRooms()
    completedToday.value = 33
    skippedCount.value = 2
})
</script>

<style scoped>
.waiting-container {
    padding: 20px;
}

.page-title {
    margin: 0 0 20px 0;
    font-size: 24px;
    color: #2c3e50;
}

.operation-card {
    margin-bottom: 20px;
    border-radius: 8px;
}

.queue-card,
.call-card,
.stats-card {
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

.call-display {
    text-align: center;
    padding: 20px;
}

.call-number {
    font-size: 72px;
    font-weight: bold;
    color: #409eff;
    margin-bottom: 20px;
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

.call-info {
    margin-bottom: 20px;
    text-align: left;
}

.call-info p {
    margin: 10px 0;
    font-size: 16px;
}

.enter-btn {
    width: 100%;
}

.stat-item {
    display: flex;
    justify-content: space-between;
    padding: 12px 0;
    border-bottom: 1px solid #eee;
}

.stat-item:last-child {
    border-bottom: none;
}

.stat-label {
    color: #606266;
}

.stat-value {
    font-size: 18px;
    font-weight: bold;
    color: #409eff;
}

:deep(.current-row) {
    background-color: #ecf5ff !important;
}
</style>

