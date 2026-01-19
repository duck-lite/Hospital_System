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
                {
                    path: '',
                    redirect: '/doctor/patients'
                },
                {
                    path: 'patients',
                    name: 'DoctorPatients',
                    component: () => import('../views/Doctor/Patients.vue')
                },
                {
                    path: 'diagnose', // 访问地址是 /doctor/diagnose
                    name: 'DoctorDiagnose',
                    component: () => import('../views/Doctor/Diagnose.vue')
                },
                {
                    path: 'current-patient',
                    name: 'DoctorCurrentPatient',
                    component: () => import('../views/Doctor/CurrentPatient.vue')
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
