import { createRouter, createWebHistory } from 'vue-router'

// 路由懒加载：访问时才加载，提升速度
const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            redirect: '/login' // 默认跳去登录页 (后续再写)
        },
        {

            path: '/login',
            name: 'Login',
            component: () => import('../views/Login/loginTo.vue')
        },
        {
            path: '/register',
            name: 'Register',
            component: () => import('../views/Login/Register.vue')
        },
        // 徐星航 - 医生工作站
        // 徐星航 - 医生工作站
        {
            path: '/doctor',
            name: 'DoctorWorkbench',
            component: () => import('../views/Doctor/Workbench.vue')
        },
        // 洪澍雨 - 管理员系统
        /*{
            path: '/admin',
            name: 'Admin',
            component: () => import('../views/Admin/AdminDashboard.vue') // 暂时还没建这个文件，不影响运行
        },*/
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
