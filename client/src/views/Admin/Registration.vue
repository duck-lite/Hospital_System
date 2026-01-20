<template>
    <div class="registration-container">
        <h2 class="page-title">📝 挂号管理</h2>

        <!-- 操作栏 -->
        <el-card class="operation-card">
            <el-row :gutter="20">
                <el-col :span="6">
                    <el-input v-model="searchForm.patientName" placeholder="患者姓名" clearable>
                        <template #prefix>
                            <el-icon>
                                <Search />
                            </el-icon>
                        </template>
                    </el-input>
                </el-col>
                <el-col :span="6">
                    <el-select v-model="searchForm.status" placeholder="挂号状态" clearable style="width: 100%">
                        <el-option label="全部" value="" />
                        <el-option label="待诊" value="待诊" />
                        <el-option label="就诊中" value="就诊中" />
                        <el-option label="已完成" value="已完成" />
                        <el-option label="已退号" value="已退号" />
                    </el-select>
                </el-col>
                <el-col :span="6">
                    <el-date-picker v-model="searchForm.date" type="date" placeholder="选择日期" style="width: 100%" />
                </el-col>
                <el-col :span="6">
                    <el-button type="primary" @click="handleSearch">
                        <el-icon>
                            <Search />
                        </el-icon>
                        查询
                    </el-button>
                    <el-button type="success" @click="showAddDialog">
                        <el-icon>
                            <Plus />
                        </el-icon>
                        新增挂号
                    </el-button>
                </el-col>
            </el-row>
        </el-card>

        <!-- 挂号列表 -->
        <el-card class="table-card">
            <el-table :data="registrationList" style="width: 100%" stripe>
                <el-table-column prop="queue_number" label="排队号" width="100" />
                <el-table-column prop="patient_name" label="患者姓名" width="120" />
                <el-table-column prop="patient_phone" label="联系电话" width="130" />
                <el-table-column prop="doctor_name" label="就诊医生" width="120" />
                <el-table-column prop="dept_name" label="科室" width="120" />
                <el-table-column prop="waiting_room_name" label="候诊室" width="150" />
                <el-table-column prop="shift_type" label="时段" width="80">
                    <template #default="scope">
                        <el-tag size="small">{{ scope.row.shift_type }}</el-tag>
                    </template>
                </el-table-column>
                <el-table-column prop="reg_time" label="挂号时间" width="160" />
                <el-table-column prop="status" label="状态" width="100">
                    <template #default="scope">
                        <el-tag :type="getStatusType(scope.row.status)">
                            {{ scope.row.status }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="操作" fixed="right" width="200">
                    <template #default="scope">
                        <el-button size="small" type="primary" @click="handleView(scope.row)">详情</el-button>
                        <el-button size="small" type="warning" @click="handleEdit(scope.row)"
                            :disabled="scope.row.status !== '待诊'">
                            修改
                        </el-button>
                        <el-button size="small" type="danger" @click="handleCancel(scope.row)"
                            :disabled="scope.row.status !== '待诊'">
                            退号
                        </el-button>
                    </template>
                </el-table-column>
            </el-table>

            <!-- 分页 -->
            <div class="pagination-container">
                <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize"
                    :page-sizes="[10, 20, 50, 100]" layout="total, sizes, prev, pager, next, jumper" :total="total"
                    @size-change="handleSizeChange" @current-change="handleCurrentChange" />
            </div>
        </el-card>

        <!-- 新增/编辑挂号对话框 -->
        <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
            <el-form :model="registrationForm" :rules="rules" ref="formRef" label-width="100px">
                <el-form-item label="患者" prop="patient_id">
                    <el-select v-model="registrationForm.patient_id" placeholder="请选择患者" filterable
                        style="width: 100%">
                        <el-option v-for="patient in patientList" :key="patient.patient_id"
                            :label="`${patient.name} (${patient.phone})`" :value="patient.patient_id" />
                    </el-select>
                </el-form-item>

                <el-form-item label="排班" prop="schedule_id">
                    <el-select v-model="registrationForm.schedule_id" placeholder="请选择排班" style="width: 100%">
                        <el-option v-for="schedule in scheduleList" :key="schedule.schedule_id"
                            :label="`${schedule.doctor_name} - ${schedule.dept_name} - ${schedule.shift_type} (剩余${schedule.left_quota}号)`"
                            :value="schedule.schedule_id" :disabled="schedule.left_quota === 0" />
                    </el-select>
                </el-form-item>

                <el-form-item label="候诊室" prop="waiting_room_id">
                    <el-select v-model="registrationForm.waiting_room_id" placeholder="请选择候诊室" style="width: 100%">
                        <el-option v-for="room in waitingRoomList" :key="room.waiting_room_id"
                            :label="`${room.room_name} (${room.location})`" :value="room.waiting_room_id" />
                    </el-select>
                </el-form-item>
            </el-form>

            <template #footer>
                <el-button @click="dialogVisible = false">取消</el-button>
                <el-button type="primary" @click="handleSubmit">确定</el-button>
            </template>
        </el-dialog>
    </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { Search, Plus } from '@element-plus/icons-vue'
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

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增挂号')
const formRef = ref(null)

// 挂号表单
const registrationForm = reactive({
    patient_id: '',
    schedule_id: '',
    waiting_room_id: ''
})

// 下拉选项
const patientList = ref([])
const scheduleList = ref([])
const waitingRoomList = ref([])

// 表单验证规则
const rules = {
    patient_id: [{ required: true, message: '请选择患者', trigger: 'change' }],
    schedule_id: [{ required: true, message: '请选择排班', trigger: 'change' }],
    waiting_room_id: [{ required: true, message: '请选择候诊室', trigger: 'change' }]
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
        registrationList.value = []
        total.value = 0
    }
}

// 获取患者列表
const fetchPatientList = async () => {
    try {
        const data = await getPatients()
        patientList.value = data
    } catch (error) {
        console.error('获取患者列表失败:', error)
        patientList.value = []
    }
}

// 获取排班列表
const fetchScheduleList = async () => {
    try {
        const data = await getAvailableSchedules()
        scheduleList.value = data
    } catch (error) {
        console.error('获取排班列表失败:', error)
        scheduleList.value = []
    }
}

// 获取候诊室列表
const fetchWaitingRoomList = async () => {
    try {
        const data = await getWaitingRooms()
        waitingRoomList.value = data
    } catch (error) {
        console.error('获取候诊室列表失败:', error)
        waitingRoomList.value = []
    }
}

// 获取状态标签类型
const getStatusType = (status) => {
    const typeMap = {
        '待诊': 'warning',
        '就诊中': 'primary',
        '已完成': 'success',
        '已退号': 'info',
        '已过期': 'danger'
    }
    return typeMap[status] || 'info'
}

// 搜索
const handleSearch = () => {
    currentPage.value = 1
    fetchRegistrationList()
}

// 显示新增对话框
const showAddDialog = () => {
    dialogTitle.value = '新增挂号'
    Object.assign(registrationForm, {
        patient_id: '',
        schedule_id: '',
        waiting_room_id: ''
    })
    dialogVisible.value = true
    fetchScheduleList() // 刷新可用排班
}

// 查看详情
const handleView = (row) => {
    ElMessageBox.alert(
        `
        <p><strong>排队号：</strong>${row.queue_number}</p>
        <p><strong>患者：</strong>${row.patient_name}</p>
        <p><strong>电话：</strong>${row.patient_phone}</p>
        <p><strong>医生：</strong>${row.doctor_name}</p>
        <p><strong>科室：</strong>${row.dept_name}</p>
        <p><strong>候诊室：</strong>${row.waiting_room_name}</p>
        <p><strong>时段：</strong>${row.shift_type}</p>
        <p><strong>挂号时间：</strong>${row.reg_time}</p>
        <p><strong>状态：</strong>${row.status}</p>
        `,
        '挂号详情',
        {
            dangerouslyUseHTMLString: true,
            confirmButtonText: '关闭'
        }
    )
}

// 编辑
const handleEdit = (row) => {
    dialogTitle.value = '修改挂号'
    Object.assign(registrationForm, {
        reg_id: row.reg_id,
        patient_id: row.patient_id,
        schedule_id: row.schedule_id,
        waiting_room_id: row.waiting_room_id
    })
    dialogVisible.value = true
    fetchScheduleList() // 刷新可用排班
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

// 提交表单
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

// 分页
const handleSizeChange = (val) => {
    pageSize.value = val
    fetchRegistrationList()
}

const handleCurrentChange = (val) => {
    currentPage.value = val
    fetchRegistrationList()
}

onMounted(() => {
    fetchRegistrationList()
    fetchPatientList()
    fetchScheduleList()
    fetchWaitingRoomList()
})
</script>

<style scoped>
.registration-container {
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

.table-card {
    border-radius: 8px;
}

.pagination-container {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
}
</style>

