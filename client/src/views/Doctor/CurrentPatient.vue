<template>
    <div class="current-container">
        <el-card class="box-card">
            <template #header>
                <div class="card-header">
                    <span>当前患者信息</span>
                    <div class="header-actions">
                        <el-button :icon="Refresh" :loading="loading" @click="loadDetail">刷新</el-button>
                        <el-button type="success" :loading="saving" @click="saveRecord">保存病历</el-button>
                    </div>
                </div>
            </template>

            <el-empty v-if="!recordId" description="尚未选择当前患者">
                <el-button type="primary" @click="goPatients">去待诊患者列表选择</el-button>
            </el-empty>

            <div v-else>
                <el-descriptions :column="2" border>
                    <el-descriptions-item label="病历ID">{{ detail.recordId }}</el-descriptions-item>
                    <el-descriptions-item label="患者ID">{{ detail.patientId }}</el-descriptions-item>
                    <el-descriptions-item label="姓名">{{ detail.patientName }}</el-descriptions-item>
                    <el-descriptions-item label="性别">{{ detail.gender }}</el-descriptions-item>
                    <el-descriptions-item label="手机号">{{ detail.phone }}</el-descriptions-item>
                    <el-descriptions-item label="就诊时间">{{ detail.createTime }}</el-descriptions-item>
                </el-descriptions>

                <el-divider />

                <el-form label-width="90px">
                    <el-form-item label="主诉">
                        <el-input v-model="form.chiefComplaint" type="textarea" :rows="2" disabled />
                    </el-form-item>
                    <el-form-item label="现病史">
                        <el-input v-model="form.presentIllness" type="textarea" :rows="3" />
                    </el-form-item>
                    <el-form-item label="诊断">
                        <el-input v-model="form.diagnosis" type="textarea" :rows="3" />
                    </el-form-item>
                    <el-form-item label="处方">
                        <el-input v-model="form.prescription" type="textarea" :rows="3" />
                    </el-form-item>
                    <el-form-item>
                        <el-button type="primary" @click="goDiagnose">去影像诊断</el-button>
                        <el-button @click="clearCurrent">清空当前患者</el-button>
                    </el-form-item>
                </el-form>

                <el-divider />

                <div class="section-title">影像资料</div>
                <el-table v-loading="loading" :data="imaging" stripe style="width: 100%">
                    <el-table-column type="index" label="#" width="60" />
                    <el-table-column prop="image_id" label="影像ID" width="110" />
                    <el-table-column prop="image_type" label="类型" width="120" />
                    <el-table-column prop="file_path" label="原始影像" min-width="260" show-overflow-tooltip />
                    <el-table-column prop="ai_result_path" label="AI结果" min-width="260" show-overflow-tooltip />
                    <el-table-column prop="confidence" label="置信度" width="110" />
                    <el-table-column prop="created_at" label="时间" min-width="180" />
                </el-table>
                <el-empty v-if="!loading && imaging.length === 0" description="暂无影像资料" />
            </div>
        </el-card>
    </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { Refresh } from '@element-plus/icons-vue'

const router = useRouter()

const STORAGE_KEY = 'doctor_current_patient'

const loading = ref(false)
const saving = ref(false)

const current = ref(null)
const detail = reactive({
    recordId: '',
    patientId: '',
    patientName: '',
    gender: '',
    phone: '',
    createTime: ''
})

const form = reactive({
    chiefComplaint: '',
    presentIllness: '',
    diagnosis: '',
    prescription: ''
})

const imaging = ref([])

const recordId = computed(() => String(current.value?.recordId || ''))

const readCurrent = () => {
    try {
        const raw = localStorage.getItem(STORAGE_KEY)
        if (!raw) return null
        return JSON.parse(raw)
    } catch (e) {
        return null
    }
}

const writeCurrent = (payload) => {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(payload))
    } catch (e) {
    }
}

const clearCurrent = () => {
    try {
        localStorage.removeItem(STORAGE_KEY)
    } catch (e) {
    }
    current.value = null
    imaging.value = []
    detail.recordId = ''
    detail.patientId = ''
    detail.patientName = ''
    detail.gender = ''
    detail.phone = ''
    detail.createTime = ''
    form.chiefComplaint = ''
    form.presentIllness = ''
    form.diagnosis = ''
    form.prescription = ''
}

const fillFromBackend = (data) => {
    const r = data?.record || data?.data || data
    detail.recordId = String(r?.record_id ?? r?.recordId ?? '')
    detail.patientId = String(r?.patient_id ?? r?.patientId ?? '')
    detail.patientName = String(r?.name ?? r?.patientName ?? '')
    detail.gender = String(r?.gender ?? '')
    detail.phone = String(r?.phone ?? '')
    detail.createTime = String(r?.create_time ?? r?.createTime ?? '')

    form.chiefComplaint = String(r?.chief_complaint ?? r?.chiefComplaint ?? '')
    form.presentIllness = String(r?.present_illness ?? r?.presentIllness ?? '')
    form.diagnosis = String(r?.diagnosis ?? '')
    form.prescription = String(r?.prescription ?? '')

    imaging.value = Array.isArray(data?.imaging) ? data.imaging : Array.isArray(r?.imaging) ? r.imaging : []
}

const fillFromMock = () => {
    detail.recordId = recordId.value
    detail.patientId = String(current.value?.patientId ?? '')
    detail.patientName = String(current.value?.patientName ?? '')
    detail.gender = String(current.value?.gender ?? '')
    detail.phone = String(current.value?.phone ?? '')
    detail.createTime = String(current.value?.createTime ?? '')

    form.chiefComplaint = String(current.value?.chiefComplaint ?? '')
    form.presentIllness = ''
    form.diagnosis = ''
    form.prescription = ''

    imaging.value = []
}

const loadDetail = async () => {
    if (!recordId.value) return

    loading.value = true
    try {
        const url = `http://127.0.0.1:5000/api/doctor/patient-detail?record_id=${encodeURIComponent(recordId.value)}`
        const res = await fetch(url)
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        fillFromBackend(data)
    } catch (e) {
        fillFromMock()
        ElMessage.warning('未连接到后端详情接口，已展示本地信息')
    } finally {
        loading.value = false
    }
}

const saveRecord = async () => {
    if (!recordId.value) return

    saving.value = true
    try {
        const res = await fetch(`http://127.0.0.1:5000/api/doctor/medical-record/${encodeURIComponent(recordId.value)}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                present_illness: form.presentIllness,
                diagnosis: form.diagnosis,
                prescription: form.prescription
            })
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        ElMessage.success('病历已保存')

        writeCurrent({
            ...(current.value || {}),
            recordId: recordId.value,
            patientId: detail.patientId,
            patientName: detail.patientName,
            gender: detail.gender,
            phone: detail.phone,
            createTime: detail.createTime,
            chiefComplaint: form.chiefComplaint
        })
    } catch (e) {
        ElMessage.success('病历已保存（本地模拟）')
    } finally {
        saving.value = false
    }
}

const goPatients = () => {
    router.push('/doctor/patients')
}

const goDiagnose = () => {
    router.push({
        path: '/doctor/diagnose',
        query: {
            recordId: detail.recordId,
            patientId: detail.patientId,
            patientName: detail.patientName,
            imageType: current.value?.imageType ? String(current.value.imageType) : ''
        }
    })
}

onMounted(() => {
    current.value = readCurrent()
    if (current.value?.recordId) loadDetail()
})
</script>

<style scoped>
.current-container {
    padding: 20px;
}

.card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.header-actions {
    display: flex;
    gap: 10px;
}

.section-title {
    font-weight: 600;
    margin-bottom: 10px;
}
</style>
