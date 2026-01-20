import request from './request'

// ============================================
// 1. Dashboard API
// ============================================

// 获取仪表盘统计数据
export function getDashboardStats() {
  return request({
    url: '/admin/dashboard/stats',
    method: 'get'
  })
}

// 获取候诊室实时状态
export function getWaitingRoomsStatus() {
  return request({
    url: '/admin/dashboard/waiting-rooms',
    method: 'get'
  })
}

// 获取今日排班概览
export function getTodaySchedules() {
  return request({
    url: '/admin/dashboard/today-schedules',
    method: 'get'
  })
}

// ============================================
// 2. Registration API
// ============================================

// 获取挂号列表
export function getRegistrations(params) {
  return request({
    url: '/admin/registrations',
    method: 'get',
    params
  })
}

// 新增挂号
export function createRegistration(data) {
  return request({
    url: '/admin/registrations',
    method: 'post',
    data
  })
}

// 修改挂号
export function updateRegistration(regId, data) {
  return request({
    url: `/admin/registrations/${regId}`,
    method: 'put',
    data
  })
}

// 退号
export function cancelRegistration(regId) {
  return request({
    url: `/admin/registrations/${regId}/cancel`,
    method: 'post'
  })
}

// ============================================
// 3. Waiting & Triage API
// ============================================

// 获取候诊队列
export function getWaitingQueue(waitingRoomId) {
  return request({
    url: `/admin/waiting/queue/${waitingRoomId}`,
    method: 'get'
  })
}

// 呼叫患者
export function callPatient(data) {
  return request({
    url: '/admin/waiting/call',
    method: 'post',
    data
  })
}

// 过号处理
export function skipPatient(data) {
  return request({
    url: '/admin/waiting/skip',
    method: 'post',
    data
  })
}

// 确认进入诊室
export function confirmEnter(data) {
  return request({
    url: '/admin/waiting/confirm-enter',
    method: 'post',
    data
  })
}

// 获取候诊室统计信息
export function getWaitingStats(waitingRoomId) {
  return request({
    url: `/admin/waiting/stats/${waitingRoomId}`,
    method: 'get'
  })
}

// ============================================
// 4. Schedule API
// ============================================

// 获取排班列表
export function getSchedules(params) {
  return request({
    url: '/admin/schedules',
    method: 'get',
    params
  })
}

// 新增排班
export function createSchedule(data) {
  return request({
    url: '/admin/schedules',
    method: 'post',
    data
  })
}

// 修改排班
export function updateSchedule(scheduleId, data) {
  return request({
    url: `/admin/schedules/${scheduleId}`,
    method: 'put',
    data
  })
}

// 切换排班状态
export function toggleScheduleStatus(scheduleId) {
  return request({
    url: `/admin/schedules/${scheduleId}/toggle-status`,
    method: 'post'
  })
}

// 删除排班
export function deleteSchedule(scheduleId) {
  return request({
    url: `/admin/schedules/${scheduleId}`,
    method: 'delete'
  })
}

// ============================================
// 5. 辅助数据API
// ============================================

// 获取患者列表
export function getPatients() {
  return request({
    url: '/admin/patients',
    method: 'get'
  })
}

// 获取可用排班列表
export function getAvailableSchedules(params) {
  return request({
    url: '/admin/schedules/available',
    method: 'get',
    params
  })
}

// 获取候诊室列表
export function getWaitingRooms() {
  return request({
    url: '/admin/waiting-rooms',
    method: 'get'
  })
}

// 获取科室列表
export function getDepartments() {
  return request({
    url: '/admin/departments',
    method: 'get'
  })
}

// 获取医生列表
export function getDoctors(params) {
  return request({
    url: '/admin/doctors',
    method: 'get',
    params
  })
}

// 获取诊室列表
export function getConsultationRooms() {
  return request({
    url: '/admin/consultation-rooms',
    method: 'get'
  })
}

