<template>
    <div class="workbench">
        <!-- 悬浮打开候诊队列按钮 -->
        <div class="queue-trigger" @click="drawerVisible = true">
            <el-button type="primary" circle size="large" :icon="List" />
            <span class="trigger-label">候诊队列</span>
        </div>

        <!-- 隐藏式侧边栏 -->
        <el-drawer v-model="drawerVisible" title="候诊患者队列" direction="ltr" size="320px">
            <div class="drawer-content">
                <div class="drawer-header-search">
                    <el-input v-model="searchName" placeholder="按姓名搜索" clearable :prefix-icon="Search" />
                </div>

                <div class="drawer-list">
                    <el-table :data="filteredWaitingList" row-key="id" :current-row-key="currentPatient?.id"
                        highlight-current-row @row-click="handleRowClick" style="width: 100%">
                        <el-table-column prop="name" label="姓名" min-width="80" />
                        <el-table-column prop="regTime" label="就诊时间" min-width="110" show-overflow-tooltip>
                            <template #default="scope">
                                {{ scope.row.regTime.split(' ')[1] }}
                            </template>
                        </el-table-column>
                        <el-table-column label="状态" width="85">
                            <template #default="scope">
                                <el-tag v-if="scope.row.callStatus === 'calling'" type="danger" effect="dark"
                                    size="small">正在呼叫</el-tag>
                                <el-tag v-else-if="scope.row.callStatus === 'entered'" type="success" size="small">已进入</el-tag>
                                <el-tag v-else-if="scope.row.callStatus === 'passed'" type="info" size="small">过号</el-tag>
                                <el-tag v-else type="warning" size="small">待诊</el-tag>
                            </template>
                        </el-table-column>
                    </el-table>
                </div>

                <div class="drawer-footer">
                    <div class="selected-info" v-if="selectedRow">
                        <span>当前选中: {{ selectedRow.name }}</span>
                    </div>
                    <div class="action-buttons">
                        <el-button @click="handlePass" :disabled="!selectedRow">过号</el-button>
                        <el-button type="warning" @click="handleCall" :disabled="!selectedRow">呼叫</el-button>
                        <el-button type="primary" @click="handleEnter" :disabled="!selectedRow">接诊</el-button>
                    </div>
                </div>
            </div>
        </el-drawer>

        <div class="columns">
            <!-- 左侧面板被移除，原来的 Center 变成左半部分，Right 变成右半部分 -->
            <el-card class="panel center">
                <template #header>
                    <div class="center-header">
                        <span class="center-title">电子病历书写</span>
                    </div>
                </template>

                <div class="center-body">
                    <el-empty v-if="!currentPatient" description="请从左侧选择患者" />

                    <div v-else class="record-wrap">
                        <div class="patient-bar">
                            <div class="patient-info-wrapper">
                                <div class="patient-main">
                                    <span class="patient-name">{{ currentPatient.name }}</span>
                                    <span class="patient-meta">{{ currentPatient.gender }} / {{ currentPatient.age }} 岁</span>
                                </div>
                                <div class="patient-meta">身份证号：{{ currentPatient.idCard }}</div>
                            </div>
                            <el-button type="info" plain size="small" @click="historyDrawerVisible = true">查看历史病历</el-button>
                        </div>

                        <el-form label-width="80px">
                            <el-form-item label="主诉">
                                <el-input v-model="recordForm.chiefComplaint" type="textarea" :rows="2" />
                            </el-form-item>
                            <el-form-item label="现病史">
                                <el-input v-model="recordForm.presentIllness" type="textarea" :rows="4" />
                            </el-form-item>
                            <el-form-item label="初步诊断">
                                <el-input v-model="recordForm.preDiagnosis" />
                            </el-form-item>
                            <el-form-item label="处方建议">
                                <el-input v-model="recordForm.prescription" type="textarea" :rows="4" />
                            </el-form-item>
                        </el-form>

                        <div class="center-actions">
                            <el-button type="info" @click="tempSave">暂存病历</el-button>
                            <el-button type="primary" @click="submitDiagnosis">提交确诊</el-button>
                        </div>
                    </div>
                </div>
            </el-card>

            <el-card class="panel right">
                <template #header>
                    <div class="right-header">
                        <span class="right-title">影像诊断与AI分析</span>
                        <div class="right-controls">
                            <span class="switch-label">显示 AI 结果</span>
                            <el-switch v-model="showAiMask" :disabled="!analyzed" />
                        </div>
                    </div>
                </template>

                <div class="right-body">
                    <el-upload
                        class="upload-area"
                        drag
                        action="#"
                        :auto-upload="false"
                        :show-file-list="false"
                        :on-change="handleFileChange"
                    >
                        <el-icon class="upload-icon"><UploadFilled /></el-icon>
                        <div class="el-upload__text">拖拽影像到此处 或 <em>点击选择</em></div>
                    </el-upload>

                    <div class="ai-actions">
                        <el-button type="primary" :loading="aiLoading" @click="startAi">
                            {{ aiLoading ? 'AI 正在推理中...' : '开始 AI 诊断' }}
                        </el-button>
                        <el-tag v-if="analyzed" type="success">AI 分析完成</el-tag>
                        <el-tag v-else type="info">待分析</el-tag>
                    </div>

                    <div class="viewer">
                        <div v-if="imageUrl" class="viewport">
                            <img :src="imageUrl" class="raw-image" alt="Imaging" />
                            <transition name="fade">
                                <div v-show="analyzed && showAiMask" class="ai-mask-layer">
                                    <div class="mock-mask-overlay"></div>
                                </div>
                            </transition>
                        </div>
                        <el-empty v-else description="请先上传影像" />
                    </div>
                </div>
            </el-card>
        </div>

        <!-- 历史病历抽屉 -->
        <el-drawer v-model="historyDrawerVisible" :title="`患者 ${currentPatient?.name || ''} - 历史病历归档`" size="40%"
            direction="rtl" :modal="false" class="history-drawer">
            <div class="history-content">
                <el-timeline>
                    <el-timeline-item v-for="(history, index) in historyList" :key="index" :timestamp="history.date"
                        placement="top">
                        <el-card class="history-card">
                            <template #header>
                                <div class="history-card-header">
                                    <el-tag :type="history.type || 'primary'">{{ history.diagnosis }}</el-tag>
                                    <span class="doctor-name">接诊医生: {{ history.doctor }}</span>
                                </div>
                            </template>
                            <div class="history-detail">
                                <p><strong>主诉：</strong>{{ history.chiefComplaint }}</p>
                                <p><strong>现病史：</strong>{{ history.presentIllness }}</p>
                                <p><strong>诊断结果：</strong>{{ history.diagnosisResult }}</p>
                                <p><strong>处方建议：</strong>{{ history.prescription }}</p>
                            </div>
                        </el-card>
                    </el-timeline-item>
                </el-timeline>
            </div>
        </el-drawer>
    </div>
</template>

<script setup>
import { computed, ref, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Search, UploadFilled, List } from '@element-plus/icons-vue'

const API_BASE = 'http://localhost:5000/api/doctor'

const searchName = ref('')
const drawerVisible = ref(false)
const historyDrawerVisible = ref(false)
const selectedRow = ref(null) // 在 Drawer 中选中的行，不一定等于 currentPatient

const historyList = ref([])
const waitingList = ref([])
const currentPatient = ref(null) // 真正进入诊室的患者

// 获取当前登录的医生ID
const getCurrentDoctorId = () => {
    const userInfo = localStorage.getItem('userInfo')
    if (userInfo) {
        const user = JSON.parse(userInfo)
        return user.user_id
    }
    return null
}

// 1. 获取候诊队列
const fetchPatients = async () => {
    const doctorId = getCurrentDoctorId()
    if (!doctorId) {
        ElMessage.error('未找到医生信息，请重新登录')
        return
    }
    
    try {
        const res = await fetch(`${API_BASE}/patients?doctor_id=${doctorId}`)
        const data = await res.json()
        if (res.ok) {
            waitingList.value = data
        } else {
            console.error('Fetch patients failed:', data)
            ElMessage.error(data.error || '获取候诊队列失败')
        }
    } catch (e) {
        console.error('Network error:', e)
        ElMessage.error('网络请求异常')
    }
}

const filteredWaitingList = computed(() => {
    const kw = searchName.value.trim().toLowerCase()
    // 后端已返回 queueNo
    if (!kw) return waitingList.value
    return waitingList.value.filter((p) => String(p.name).toLowerCase().includes(kw))
})

const handleRowClick = (row) => {
    selectedRow.value = row
}

// 2. 呼叫患者
const handleCall = async () => {
    if (!selectedRow.value) return
    try {
        const res = await fetch(`${API_BASE}/patients/call`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ regId: selectedRow.value.regId })
        })
        const data = await res.json()
        
        if (res.ok) {
            selectedRow.value.callStatus = 'calling'
            ElMessage.warning(`正在呼叫 ${selectedRow.value.name} ...`)
        } else {
            ElMessage.error(data.error || '呼叫失败')
        }
    } catch (e) {
        ElMessage.error('网络请求异常')
    }
}

const handlePass = () => {
    if (!selectedRow.value) return
    // 暂无后端接口，前端模拟
    selectedRow.value.callStatus = 'passed'
    ElMessage.info(`患者 ${selectedRow.value.name} 已过号`)
}

const handleEnter = () => {
    if (!selectedRow.value) return
    selectedRow.value.callStatus = 'entered'
    currentPatient.value = { ...selectedRow.value }
    drawerVisible.value = false
    ElMessage.success(`开始接诊：${selectedRow.value.name}`)
}

const refreshQueue = () => {
    fetchPatients()
    ElMessage.success('队列已刷新')
}

const recordForm = ref({
    chiefComplaint: '',
    presentIllness: '',
    preDiagnosis: '',
    prescription: ''
})

const imageUrl = ref('')
const aiLoading = ref(false)
const analyzed = ref(false)
const showAiMask = ref(true)

// 3. 监听患者切换，获取历史病历
watch(
    () => currentPatient.value?.id,
    async (newVal) => {
        if (!newVal) return
        
        // 重置表单
        recordForm.value = {
            chiefComplaint: '',
            presentIllness: '',
            preDiagnosis: '',
            prescription: ''
        }
        imageUrl.value = ''
        aiLoading.value = false
        analyzed.value = false
        showAiMask.value = true
        
        // 获取历史病历
        if (currentPatient.value.patientId) {
             try {
                const res = await fetch(`${API_BASE}/patient/${currentPatient.value.patientId}/history`)
                if (res.ok) {
                    historyList.value = await res.json()
                }
             } catch (e) {
                 console.error(e)
             }
        }
    }
)

const tempSave = () => {
    ElMessage.success('已暂存（本地）')
}

// 4. 提交确诊
const submitDiagnosis = async () => {
    if (!currentPatient.value) return
    
    const payload = {
        regId: currentPatient.value.regId,
        patientId: currentPatient.value.patientId,
        chiefComplaint: recordForm.value.chiefComplaint,
        presentIllness: recordForm.value.presentIllness,
        preDiagnosis: recordForm.value.preDiagnosis,
        prescription: recordForm.value.prescription
    }
    
    try {
        const res = await fetch(`${API_BASE}/diagnose/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        const data = await res.json()
        
        if (res.ok) {
            ElMessage.success('诊断提交成功')
            // 更新当前患者状态或清空
            currentPatient.value = null
            fetchPatients() // 刷新队列
        } else {
            ElMessage.error(data.error || '提交失败')
        }
    } catch (e) {
        ElMessage.error('提交异常')
    }
}

const handleFileChange = (uploadFile) => {
    imageUrl.value = URL.createObjectURL(uploadFile.raw)
    analyzed.value = false
    showAiMask.value = true
}

const startAi = () => {
    if (!imageUrl.value) {
        ElMessage.warning('请先选择一张图片')
        return
    }

    aiLoading.value = true
    analyzed.value = false

    setTimeout(() => {
        aiLoading.value = false
        analyzed.value = true
        ElMessage.success('AI 分析完成')
    }, 2000)
}

onMounted(() => {
    fetchPatients()
})
</script>

<style scoped>
.workbench {
    height: calc(100vh - 60px);
    padding: 16px;
    overflow: hidden;
    position: relative;
}

.queue-trigger {
    position: absolute;
    top: 20px;
    left: 20px;
    z-index: 2000;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    cursor: pointer;
}

.trigger-label {
    font-size: 12px;
    color: #409eff;
    font-weight: 500;
    text-shadow: 0 1px 2px rgba(255, 255, 255, 0.8);
}

.columns {
    height: 100%;
    display: flex;
    gap: 16px;
    padding-left: 80px;
    /* 留出左侧按钮空间 */
}

.panel {
    height: 100%;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.panel :deep(.el-card__body) {
    flex: 1;
    overflow: auto;
}

/* Drawer Styles */
.drawer-content {
    height: 100%;
    display: flex;
    flex-direction: column;
    padding: 20px;
}

.drawer-header-search {
    margin-bottom: 16px;
}

.drawer-list {
    flex: 1;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.drawer-list :deep(.el-table) {
    flex: 1;
}

.drawer-footer {
    margin-top: 16px;
    border-top: 1px solid #eee;
    padding-top: 16px;
}

.selected-info {
    margin-bottom: 12px;
    font-size: 14px;
    color: #606266;
    font-weight: 500;
}

.action-buttons {
    display: flex;
    gap: 10px;
}

.action-buttons .el-button {
    flex: 1;
}

/* Center & Right Panels */
.center-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.center-title {
    font-weight: 600;
}

.center-body {
    height: 100%;
    display: flex;
    flex-direction: column;
}

.record-wrap {
    height: 100%;
    display: flex;
    flex-direction: column;
}

.patient-bar {
    border: 1px solid #ebeef5;
    border-radius: 6px;
    padding: 10px 12px;
    margin-bottom: 12px;
    background: #fafafa;
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
}

.patient-info-wrapper {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.patient-main {
    display: flex;
    gap: 10px;
    align-items: baseline;
}

.patient-name {
    font-weight: 600;
    font-size: 16px;
}

.patient-meta {
    color: #606266;
    font-size: 13px;
}

/* History Drawer Styles */
.history-content {
    padding: 20px;
}

.history-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.doctor-name {
    font-size: 12px;
    color: #909399;
}

.history-detail p {
    margin: 4px 0;
    font-size: 14px;
    line-height: 1.5;
}

.history-drawer :deep(.el-drawer__body) {
    overflow-y: auto;
    background-color: #f5f7fa;
}

.history-drawer :deep(.el-drawer__header) {
    margin-bottom: 0;
    padding: 20px;
    border-bottom: 1px solid #e4e7ed;
}

.center-actions {
    margin-top: auto;
    display: flex;
    gap: 10px;
    justify-content: flex-end;
    padding-top: 10px;
}

.right-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
}

.right-title {
    font-weight: 600;
}

.right-controls {
    display: flex;
    align-items: center;
    gap: 8px;
}

.switch-label {
    color: #606266;
    font-size: 13px;
}

.right-body {
    height: 100%;
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.upload-area {
    width: 100%;
}

.upload-icon {
    font-size: 28px;
    color: #909399;
    margin-bottom: 6px;
}

.ai-actions {
    display: flex;
    align-items: center;
    gap: 10px;
}

.ai-actions :deep(.el-button) {
    flex: 0 0 auto;
}

.viewer {
    flex: 1;
    background-color: #000;
    border-radius: 6px;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}

.viewport {
    position: relative;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
}

.raw-image {
    max-width: 100%;
    max-height: 100%;
    display: block;
}

.ai-mask-layer {
    position: absolute;
    inset: 0;
    pointer-events: none;
    display: flex;
    justify-content: center;
    align-items: center;
}

.mock-mask-overlay {
    width: 32%;
    height: 32%;
    background-color: rgba(255, 0, 0, 0.35);
    border: 2px solid rgba(255, 0, 0, 0.9);
    border-radius: 50%;
    box-shadow: 0 0 18px rgba(255, 0, 0, 0.9);
}

.fade-enter-active,
.fade-leave-active {
    transition: opacity 0.35s ease;
}

.fade-enter-from,
.fade-leave-to {
    opacity: 0;
}

.center {
    flex: 1;
    min-width: 0;
}

.right {
    flex: 1;
    min-width: 0;
}

.placeholder {
    min-height: 1200px;
}
</style>
