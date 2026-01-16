import { createRouter, createWebHistory } from 'vue-router'

// 路由懒加载：访问时才加载，提升速度
const router = createRouter({
        history: createWebHistory(import.meta.env.BASE_URL),
        routes: [
        {
            path: '/',
            redirect: '/login' 
        },
        {

            path: '/login',
            name: 'Login',
            component: () => import('../views/Login/loginTo.vue')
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
            component: () => import('../views/Admin/AdminDashboard.vue') // 暂时还没建这个文件，不影响运行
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