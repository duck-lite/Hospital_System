import { createRouter, createWebHistory } from 'vue-router'

// 路由懒加载：访问时才加载，提升速度
const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            redirect: '/login' // 默认跳去登录页 (后续再写)
        },
        // 徐星航 - 医生工作站
        // 徐星航 - 医生工作站
        {
            path: '/doctor',
            name: 'Doctor',
            component: () => import('../views/Doctor/DoctorLayout.vue'),
            children: [
                // 把这里改掉
                {
                    path: 'diagnose', // 访问地址是 /doctor/diagnose
                    name: 'DoctorDiagnose',
                    component: () => import('../views/Doctor/Diagnose.vue')
                }
            ]
        },
        // 洪澍雨 - 管理员系统
        {
            path: '/admin',
            name: 'Admin',
            component: () => import('../views/Admin/AdminLayout.vue'),
            redirect: '/admin/dashboard',
            children: [
                {
                    path: 'dashboard',
                    name: 'AdminDashboard',
                    component: () => import('../views/Admin/Dashboard.vue')
                },
                {
                    path: 'registration',
                    name: 'AdminRegistration',
                    component: () => import('../views/Admin/Registration.vue')
                },
                {
                    path: 'waiting',
                    name: 'AdminWaiting',
                    component: () => import('../views/Admin/Waiting.vue')
                },
                {
                    path: 'schedule',
                    name: 'AdminSchedule',
                    component: () => import('../views/Admin/Schedule.vue')
                },
                {
                    path: 'triage',
                    name: 'AdminTriage',
                    component: () => import('../views/Admin/Triage.vue')
                }
            ]
        },
        // 陈鹏 - 患者服务
        {
            path: '/patient',
            name: 'Patient',
            component: () => import('../views/Patient/PatientHome.vue')
        }
    ]
})

export default router