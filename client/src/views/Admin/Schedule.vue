<template>
    <div class="schedule-container">
        <h2 class="page-title">📅 排班管理</h2>

        <!-- 操作栏 -->
        <el-card class="operation-card">
            <el-row :gutter="20">
                <el-col :span="6">
                    <el-date-picker v-model="searchForm.date" type="date" placeholder="选择日期" style="width: 100%" />
                </el-col>
                <el-col :span="6">
                    <el-select v-model="searchForm.dept_id" placeholder="选择科室" clearable style="width: 100%">
                        <el-option label="全部" value="" />
                        <el-option v-for="dept in deptList" :key="dept.dept_id" :label="dept.dept_name"
                            :value="dept.dept_id" />
                    </el-select>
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
                        新增排班
                    </el-button>
                </el-col>
            </el-row>
        </el-card>

        <!-- 排班列表 -->
        <el-card class="table-card">
            <el-table :data="scheduleList" style="width: 100%" stripe>
                <el-table-column prop="work_date" label="日期" width="120" />
                <el-table-column prop="shift_type" label="时段" width="100">
                    <template #default="scope">
                        <el-tag>{{ scope.row.shift_type }}</el-tag>
                    </template>
                </el-table-column>
                <el-table-column prop="doctor_name" label="医生" width="120" />
                <el-table-column prop="dept_name" label="科室" width="120" />
                <el-table-column prop="room_number" label="诊室" width="100" />
                <el-table-column prop="total_quota" label="总号源" width="100" />
                <el-table-column prop="left_quota" label="剩余号源" width="100">
                    <template #default="scope">
                        <span :style="{ color: scope.row.left_quota > 10 ? '#67c23a' : '#f56c6c' }">
                            {{ scope.row.left_quota }}
                        </span>
                    </template>
                </el-table-column>
                <el-table-column label="预约率" width="150">
                    <template #default="scope">
                        <el-progress
                            :percentage="Math.round((scope.row.total_quota - scope.row.left_quota) / scope.row.total_quota * 100)"
                            :color="getProgressColor(scope.row.left_quota, scope.row.total_quota)" />
                    </template>
                </el-table-column>
                <el-table-column prop="status" label="状态" width="100">
                    <template #default="scope">
                        <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
                            {{ scope.row.status === 1 ? '正常' : '停诊' }}
                        </el-tag>
                    </template>
                </el-table-column>
                <el-table-column label="操作" fixed="right" width="200">
                    <template #default="scope">
                        <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
                        <el-button size="small" :type="scope.row.status === 1 ? 'warning' : 'success'"
                            @click="handleToggleStatus(scope.row)">
                            {{ scope.row.status === 1 ? '停诊' : '启用' }}
                        </el-button>
                        <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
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

        <!-- 新增/编辑排班对话框 -->
        <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
            <el-form :model="scheduleForm" :rules="rules" ref="formRef" label-width="100px">
                <el-form-item label="科室" prop="dept_id">
                    <el-select v-model="scheduleForm.dept_id" placeholder="请选择科室" style="width: 100%"
                        @change="handleDeptChange">
                        <el-option v-for="dept in deptList" :key="dept.dept_id" :label="dept.dept_name"
                            :value="dept.dept_id" />
                    </el-select>
                </el-form-item>

                <el-form-item label="医生" prop="doctor_id">
                    <el-select v-model="scheduleForm.doctor_id" placeholder="请选择医生" style="width: 100%">
                        <el-option v-for="doctor in doctorList" :key="doctor.doctor_id"
                            :label="`${doctor.name} (${doctor.title})`" :value="doctor.doctor_id" />
                    </el-select>
                </el-form-item>

                <el-form-item label="诊室" prop="room_id">
                    <el-select v-model="scheduleForm.room_id" placeholder="请选择诊室" style="width: 100%">
                        <el-option v-for="room in roomList" :key="room.room_id" :label="room.room_number"
                            :value="room.room_id" />
                    </el-select>
                </el-form-item>

                <el-form-item label="日期" prop="work_date">
                    <el-date-picker v-model="scheduleForm.work_date" type="date" placeholder="选择日期"
                        style="width: 100%" />
                </el-form-item>

                <el-form-item label="时段" prop="shift_type">
                    <el-select v-model="scheduleForm.shift_type" placeholder="请选择时段" style="width: 100%">
                        <el-option label="上午" value="上午" />
                        <el-option label="下午" value="下午" />
                        <el-option label="晚间" value="晚间" />
                    </el-select>
                </el-form-item>

                <el-form-item label="号源总数" prop="total_quota">
                    <el-input-number v-model="scheduleForm.total_quota" :min="1" :max="100" style="width: 100%" />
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

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('新增排班')
const formRef = ref(null)

// 排班表单
const scheduleForm = reactive({
    dept_id: '',
    doctor_id: '',
    room_id: '',
    work_date: '',
    shift_type: '',
    total_quota: 30
})

// 下拉选项
const deptList = ref([])
const doctorList = ref([])
const roomList = ref([])

// 表单验证规则
const rules = {
    dept_id: [{ required: true, message: '请选择科室', trigger: 'change' }],
    doctor_id: [{ required: true, message: '请选择医生', trigger: 'change' }],
    room_id: [{ required: true, message: '请选择诊室', trigger: 'change' }],
    work_date: [{ required: true, message: '请选择日期', trigger: 'change' }],
    shift_type: [{ required: true, message: '请选择时段', trigger: 'change' }],
    total_quota: [{ required: true, message: '请输入号源总数', trigger: 'blur' }]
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
        scheduleList.value = []
        total.value = 0
    }
}

// 获取科室列表
const fetchDeptList = async () => {
    try {
        const data = await getDepartments()
        deptList.value = data
    } catch (error) {
        console.error('获取科室列表失败:', error)
        deptList.value = []
    }
}

// 获取医生列表
const fetchDoctorList = async (deptId) => {
    try {
        const params = deptId ? { dept_id: deptId } : {}
        const data = await getDoctors(params)
        doctorList.value = data
    } catch (error) {
        console.error('获取医生列表失败:', error)
        doctorList.value = []
    }
}

// 获取诊室列表
const fetchRoomList = async () => {
    try {
        const data = await getConsultationRooms()
        roomList.value = data
    } catch (error) {
        console.error('获取诊室列表失败:', error)
        roomList.value = []
    }
}

// 科室变化时更新医生列表
const handleDeptChange = (deptId) => {
    scheduleForm.doctor_id = ''
    fetchDoctorList(deptId)
}

// 获取进度条颜色
const getProgressColor = (left, total) => {
    const rate = (total - left) / total
    if (rate < 0.5) return '#67c23a'
    if (rate < 0.8) return '#e6a23c'
    return '#f56c6c'
}

// 搜索
const handleSearch = () => {
    currentPage.value = 1
    fetchScheduleList()
}

// 显示新增对话框
const showAddDialog = () => {
    dialogTitle.value = '新增排班'
    Object.assign(scheduleForm, {
        dept_id: '',
        doctor_id: '',
        room_id: '',
        work_date: '',
        shift_type: '',
        total_quota: 30
    })
    dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
    dialogTitle.value = '编辑排班'
    Object.assign(scheduleForm, {
        schedule_id: row.schedule_id,
        dept_id: row.dept_id,
        doctor_id: row.doctor_id,
        room_id: row.room_id,
        work_date: row.work_date,
        shift_type: row.shift_type,
        total_quota: row.total_quota
    })
    // 加载对应科室的医生列表
    fetchDoctorList(row.dept_id)
    dialogVisible.value = true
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

// 提交表单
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

// 分页
const handleSizeChange = (val) => {
    pageSize.value = val
    fetchScheduleList()
}

const handleCurrentChange = (val) => {
    currentPage.value = val
    fetchScheduleList()
}

onMounted(() => {
    fetchScheduleList()
    fetchDeptList()
    fetchDoctorList()
    fetchRoomList()
})
</script>

<style scoped>
.schedule-container {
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

