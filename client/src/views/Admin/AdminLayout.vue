<template>
    <div class="common-layout">
        <el-container>
            <el-aside width="220px" class="admin-aside">
                <div class="logo">
                    <h3>🏥 管理系统</h3>
                    <p>洪澍雨 (Admin)</p>
                </div>

                <el-menu router :default-active="$route.path" class="el-menu-vertical-demo" background-color="#2c3e50"
                    text-color="#ecf0f1" active-text-color="#3498db">
                    <el-menu-item index="/admin/dashboard">
                        <el-icon>
                            <DataAnalysis />
                        </el-icon>
                        <span>数据总览</span>
                    </el-menu-item>

                    <el-menu-item index="/admin/registration">
                        <el-icon>
                            <DocumentAdd />
                        </el-icon>
                        <span>挂号管理</span>
                    </el-menu-item>

                    <el-menu-item index="/admin/waiting">
                        <el-icon>
                            <Clock />
                        </el-icon>
                        <span>候诊管理</span>
                    </el-menu-item>

                    <el-menu-item index="/admin/schedule">
                        <el-icon>
                            <Calendar />
                        </el-icon>
                        <span>排班管理</span>
                    </el-menu-item>

                    <el-menu-item index="/admin/triage">
                        <el-icon>
                            <Bell />
                        </el-icon>
                        <span>分诊叫号</span>
                    </el-menu-item>
                </el-menu>
            </el-aside>

            <el-container>
                <el-header class="admin-header">
                    <span>当前时间：{{ currentTime }}</span>
                    <el-button type="danger" size="small">退出登录</el-button>
                </el-header>

                <el-main>
                    <router-view></router-view>
                </el-main>
            </el-container>
        </el-container>
    </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { DataAnalysis, DocumentAdd, Clock, Calendar, Bell } from '@element-plus/icons-vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const currentTime = ref('')

// 更新当前时间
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
    updateTime()
    timer = setInterval(updateTime, 1000)
})

onUnmounted(() => {
    if (timer) clearInterval(timer)
})
</script>

<style scoped>
.admin-aside {
    background-color: #2c3e50;
    height: 100vh;
    color: #ecf0f1;
}

.logo {
    padding: 20px;
    text-align: center;
    border-bottom: 1px solid #34495e;
}

.logo h3 {
    margin: 0 0 10px 0;
    font-size: 20px;
    color: #3498db;
}

.logo p {
    margin: 0;
    font-size: 14px;
    color: #95a5a6;
}

.admin-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    display: flex;
    justify-content: space-between;
    align-items: center;
    line-height: 60px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>

