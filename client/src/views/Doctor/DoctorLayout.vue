<template>
    <div class="common-layout">
        <el-container>
            <el-aside width="200px" class="doctor-aside">
                <div class="logo">
                    <h3>医生工作站</h3>
                    <p>Dr. Xu (队长)</p>
                </div>

                <el-menu router :default-active="$route.path" class="el-menu-vertical-demo" background-color="#545c64"
                    text-color="#fff" active-text-color="#ffd04b">
                    <el-menu-item index="/doctor/patients">
                        <el-icon>
                            <Monitor />
                        </el-icon>
                        <span>待诊患者列表</span>
                    </el-menu-item>

                    <el-menu-item index="/doctor/current-patient">
                        <el-icon>
                            <User />
                        </el-icon>
                        <span>当前患者信息</span>
                    </el-menu-item>

                    <el-menu-item index="/doctor/diagnose">
                        <el-icon>
                            <Picture />
                        </el-icon>
                        <span>影像诊断中心</span>
                    </el-menu-item>

                    <el-menu-item index="/doctor/history">
                        <el-icon>
                            <Document />
                        </el-icon>
                        <span>病历归档</span>
                    </el-menu-item>
                </el-menu>
            </el-aside>

            <el-container>
                <el-header class="doctor-header">
                    <span>当前科室：放射科 / 诊室：301</span>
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
import { Monitor, Picture, Document, User } from '@element-plus/icons-vue'
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<style scoped>
.doctor-aside {
    background-color: #545c64;
    height: 100vh;
    color: white;
}

.logo {
    padding: 20px;
    text-align: center;
    border-bottom: 1px solid #666;
}

.doctor-header {
    background-color: #fff;
    border-bottom: 1px solid #ddd;
    display: flex;
    justify-content: space-between;
    align-items: center;
    line-height: 60px;
}
</style>
