<template>
    <div class="dashboard-container">
        <h2 class="page-title">📊 数据总览</h2>

        <!-- 统计卡片 -->
        <el-row :gutter="20" class="stats-row">
            <el-col :span="6">
                <el-card class="stat-card card-blue">
                    <div class="stat-content">
                        <el-icon class="stat-icon">
                            <User />
                        </el-icon>
                        <div class="stat-info">
                            <div class="stat-value">{{ stats.todayRegistrations }}</div>
                            <div class="stat-label">今日挂号</div>
                        </div>
                    </div>
                </el-card>
            </el-col>

            <el-col :span="6">
                <el-card class="stat-card card-green">
                    <div class="stat-content">
                        <el-icon class="stat-icon">
                            <Clock />
                        </el-icon>
                        <div class="stat-info">
                            <div class="stat-value">{{ stats.waitingPatients }}</div>
                            <div class="stat-label">候诊人数</div>
                        </div>
                    </div>
                </el-card>
            </el-col>

            <el-col :span="6">
                <el-card class="stat-card card-orange">
                    <div class="stat-content">
                        <el-icon class="stat-icon">
                            <Checked />
                        </el-icon>
                        <div class="stat-info">
                            <div class="stat-value">{{ stats.completedToday }}</div>
                            <div class="stat-label">已完成</div>
                        </div>
                    </div>
                </el-card>
            </el-col>

            <el-col :span="6">
                <el-card class="stat-card card-purple">
                    <div class="stat-content">
                        <el-icon class="stat-icon">
                            <UserFilled />
                        </el-icon>
                        <div class="stat-info">
                            <div class="stat-value">{{ stats.onDutyDoctors }}</div>
                            <div class="stat-label">在岗医生</div>
                        </div>
                    </div>
                </el-card>
            </el-col>
        </el-row>

        <!-- 候诊室实时状态 -->
        <el-card class="section-card">
            <template #header>
                <div class="card-header">
                    <span>🏥 候诊室实时状态</span>
                </div>
            </template>
            <el-table :data="waitingRooms" style="width: 100%">
                <el-table-column prop="room_name" label="候诊室名称" width="200" />
                <el-table-column prop="location" label="位置" width="200" />
                <el-table-column prop="current_count" label="当前人数" width="120">
                    <template #default="scope">
                        <el-tag :type="getCountTagType(scope.row.current_count, scope.row.max_capacity)">
                            {{ scope.row.current_count }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column prop="max_capacity" label="最大容量" width="120" />
                <el-table-column label="占用率" width="200">
                    <template #default="scope">
                        <el-progress :percentage="getOccupancyRate(scope.row.current_count, scope.row.max_capacity)"
                            :color="getProgressColor(scope.row.current_count, scope.row.max_capacity)" />
                    </template>
                </el-table-column>
                <el-table-column label="状态">
                    <template #default="scope">
                        <el-tag :type="scope.row.current_count < scope.row.max_capacity ? 'success' : 'danger'">
                            {{ scope.row.current_count < scope.row.max_capacity ? '正常' : '已满' }}
                        </el-tag>
                    </template>
                </el-table-column>
            </el-table>
        </el-card>

        <!-- 今日排班概览 -->
        <el-card class="section-card">
            <template #header>
                <div class="card-header">
                    <span>📅 今日排班概览</span>
                </div>
            </template>
            <el-table :data="todaySchedules" style="width: 100%">
                <el-table-column prop="doctor_name" label="医生" width="120" />
                <el-table-column prop="dept_name" label="科室" width="150" />
                <el-table-column prop="room_number" label="诊室" width="100" />
                <el-table-column prop="shift_type" label="时段" width="100">
                    <template #default="scope">
                        <el-tag>{{ scope.row.shift_type }}</el-tag>
                    </template>
                </el-table-column>
                <el-table-column prop="total_quota" label="总号源" width="100" />
                <el-table-column prop="left_quota" label="剩余号源" width="100">
                    <template #default="scope">
                        <span :style="{ color: scope.row.left_quota > 10 ? '#67c23a' : '#f56c6c' }">
                            {{ scope.row.left_quota }}
                        </span>
                    </template>
                </el-table-column>
                <el-table-column label="预约率" width="200">
                    <template #default="scope">
                        <el-progress
                            :percentage="Math.round((scope.row.total_quota - scope.row.left_quota) / scope.row.total_quota * 100)" />
                    </template>
                </el-table-column>
                <el-table-column label="状态">
                    <template #default="scope">
                        <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                            {{ scope.row.status === 1 ? '正常' : '停诊' }}
                        </el-tag>
                    </template>
                </el-table-column>
            </el-table>
        </el-card>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { User, Clock, Checked, UserFilled } from '@element-plus/icons-vue'
import { getDashboardStats, getWaitingRoomsStatus, getTodaySchedules } from '@/api/admin'
import { ElMessage } from 'element-plus'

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
        // 使用模拟数据作为后备
        stats.value = {
            todayRegistrations: 0,
            waitingPatients: 0,
            completedToday: 0,
            onDutyDoctors: 0
        }
    }
}

// 获取候诊室数据
const fetchWaitingRooms = async () => {
    try {
        const data = await getWaitingRoomsStatus()
        waitingRooms.value = data
    } catch (error) {
        console.error('获取候诊室数据失败:', error)
        waitingRooms.value = []
    }
}

// 获取今日排班
const fetchTodaySchedules = async () => {
    try {
        const data = await getTodaySchedules()
        todaySchedules.value = data
    } catch (error) {
        console.error('获取今日排班失败:', error)
        todaySchedules.value = []
    }
}

// 计算占用率
const getOccupancyRate = (current, max) => {
    return Math.round((current / max) * 100)
}

// 获取进度条颜色
const getProgressColor = (current, max) => {
    const rate = current / max
    if (rate < 0.5) return '#67c23a'
    if (rate < 0.8) return '#e6a23c'
    return '#f56c6c'
}

// 获取人数标签类型
const getCountTagType = (current, max) => {
    const rate = current / max
    if (rate < 0.5) return 'success'
    if (rate < 0.8) return 'warning'
    return 'danger'
}

onMounted(() => {
    fetchStats()
    fetchWaitingRooms()
    fetchTodaySchedules()
})
</script>

<style scoped>
.dashboard-container {
    padding: 20px;
}

.page-title {
    margin: 0 0 20px 0;
    font-size: 24px;
    color: #2c3e50;
}

.stats-row {
    margin-bottom: 20px;
}

.stat-card {
    border-radius: 8px;
    transition: transform 0.3s;
}

.stat-card:hover {
    transform: translateY(-5px);
}

.card-blue {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.card-green {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
}

.card-orange {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
}

.card-purple {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
    color: white;
}

.stat-content {
    display: flex;
    align-items: center;
    gap: 20px;
}

.stat-icon {
    font-size: 48px;
    opacity: 0.8;
}

.stat-info {
    flex: 1;
}

.stat-value {
    font-size: 32px;
    font-weight: bold;
    margin-bottom: 5px;
}

.stat-label {
    font-size: 14px;
    opacity: 0.9;
}

.section-card {
    margin-bottom: 20px;
    border-radius: 8px;
}

.card-header {
    font-size: 18px;
    font-weight: bold;
    color: #2c3e50;
}
</style>

