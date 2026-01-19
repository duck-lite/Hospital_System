<template>
    <div class="patients-container">
        <el-card class="box-card">
            <template #header>
                <div class="card-header">
                    <span>待诊患者列表</span>
                    <div class="header-actions">
                        <el-button :icon="Refresh" :loading="loading" @click="loadPatients">刷新</el-button>
                    </div>
                </div>
            </template>

            <div class="toolbar">
                <el-input
                    v-model="keyword"
                    placeholder="搜索：姓名 / 手机号 / 病历ID"
                    clearable
                    :prefix-icon="Search"
                    style="max-width: 360px"
                />
            </div>

            <el-table
                v-loading="loading"
                :data="filteredPatients"
                row-key="recordId"
                stripe
                style="width: 100%"
            >
                <el-table-column type="index" label="#" width="60" />
                <el-table-column prop="recordId" label="病历ID" width="110" />
                <el-table-column prop="patientId" label="患者ID" width="110" />
                <el-table-column prop="patientName" label="姓名" min-width="120" />
                <el-table-column prop="gender" label="性别" width="80" />
                <el-table-column prop="chiefComplaint" label="主诉" min-width="240" show-overflow-tooltip />
                <el-table-column prop="createTime" label="到诊时间" min-width="180" />
                <el-table-column label="状态" width="100">
                    <template #default="scope">
                        <el-tag v-if="scope.row.status === 'accepted'" type="success">已接诊</el-tag>
                        <el-tag v-else type="warning">待接诊</el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="操作" width="220" fixed="right">
                    <template #default="scope">
                        <el-button
                            type="primary"
                            size="small"
                            :disabled="scope.row.status === 'accepted'"
                            @click="acceptPatient(scope.row)"
                        >
                            接诊
                        </el-button>
                        <el-button type="success" size="small" @click="goDiagnose(scope.row)">去诊断</el-button>
                    </template>
                </el-table-column>
            </el-table>

            <el-empty v-if="!loading && filteredPatients.length === 0" description="暂无待诊患者" />
        </el-card>
    </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { Refresh, Search } from '@element-plus/icons-vue'

const router = useRouter()

const loading = ref(false)
const keyword = ref('')
const patients = ref([])

const STORAGE_KEY = 'doctor_current_patient'

const setCurrentPatient = (row) => {
    try {
        localStorage.setItem(
            STORAGE_KEY,
            JSON.stringify({
                recordId: row.recordId,
                patientId: row.patientId,
                patientName: row.patientName,
                gender: row.gender,
                phone: row.phone,
                chiefComplaint: row.chiefComplaint,
                createTime: row.createTime,
                imageType: row.imageType
            })
        )
    } catch (e) {
    }
}

const mockPatients = [
    {
        recordId: 1001,
        patientId: 1,
        patientName: '张三',
        gender: '男',
        phone: '13800000001',
        chiefComplaint: '胸闷、咳嗽 3 天，疑似肺部感染',
        createTime: '2026-01-18 09:12:00',
        imageType: '2D-CT',
        status: 'waiting'
    },
    {
        recordId: 1002,
        patientId: 2,
        patientName: '李四',
        gender: '女',
        phone: '13800000002',
        chiefComplaint: '体检发现肺结节，复查 CT',
        createTime: '2026-01-18 09:28:00',
        imageType: '2D-CT',
        status: 'waiting'
    },
    {
        recordId: 1003,
        patientId: 3,
        patientName: '王五',
        gender: '男',
        phone: '13800000003',
        chiefComplaint: '胸痛伴呼吸困难，需排除气胸',
        createTime: '2026-01-18 10:05:00',
        imageType: '2D-XRay',
        status: 'waiting'
    }
]

const filteredPatients = computed(() => {
    const kw = keyword.value.trim().toLowerCase()
    if (!kw) return patients.value
    return patients.value.filter((p) => {
        const hay = [p.patientName, String(p.phone || ''), String(p.recordId), String(p.patientId)]
            .join(' ')
            .toLowerCase()
        return hay.includes(kw)
    })
})

const mapBackendRow = (row) => {
    const recordId = row.record_id ?? row.recordId
    const patientId = row.patient_id ?? row.patientId
    const patientName = row.name ?? row.patientName
    const gender = row.gender
    const phone = row.phone
    const chiefComplaint = row.chief_complaint ?? row.chiefComplaint
    const createTime = row.create_time ?? row.createTime

    return {
        recordId,
        patientId,
        patientName,
        gender,
        phone,
        chiefComplaint,
        createTime: typeof createTime === 'string' ? createTime : String(createTime),
        imageType: row.image_type ?? row.imageType ?? '',
        status: 'waiting'
    }
}

const loadPatients = async () => {
    loading.value = true
    try {
        const res = await fetch('http://127.0.0.1:5000/api/doctor/waiting-patients')
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        const list = data?.data ?? data?.patients ?? data
        if (!Array.isArray(list)) throw new Error('Invalid response')
        const mapped = list.map(mapBackendRow)

        if (mapped.length === 0) {
            patients.value = mockPatients
            ElMessage.info('后端暂无待诊数据，已展示示例数据')
        } else {
            patients.value = mapped
        }
    } catch (e) {
        patients.value = mockPatients
        ElMessage.warning('未连接到后端接口，已展示示例数据')
    } finally {
        loading.value = false
    }
}

const acceptPatient = async (row) => {
    if (row.status === 'accepted') return

    try {
        const res = await fetch(`http://127.0.0.1:5000/api/doctor/accept-patient/${row.recordId}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ doctor_id: 1 })
        })

        if (res.ok) {
            row.status = 'accepted'
            setCurrentPatient(row)
            ElMessage.success('接诊成功')
            return
        }
    } catch (e) {
    }

    row.status = 'accepted'
    setCurrentPatient(row)
    ElMessage.success('接诊成功（本地模拟）')
}

const goDiagnose = (row) => {
    setCurrentPatient(row)
    router.push({
        path: '/doctor/diagnose',
        query: {
            recordId: String(row.recordId ?? ''),
            patientId: String(row.patientId ?? ''),
            patientName: String(row.patientName ?? ''),
            imageType: String(row.imageType ?? '')
        }
    })
}

onMounted(() => {
    loadPatients()
})
</script>

<style scoped>
.patients-container {
    padding: 20px;
}

.card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.header-actions {
    display: flex;
    gap: 8px;
}

.toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 14px;
}
</style>
