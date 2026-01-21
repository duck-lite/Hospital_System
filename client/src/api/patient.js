/**
 * Patient API
 * 患者模块相关的API接口
 */

import axios from 'axios'

const API_BASE_URL = 'http://localhost:5000/api/patient'

/**
 * 患者注册
 * @param {Object} patientData - 患者信息
 * @returns {Promise}
 */
export const register = (patientData) => {
  return axios.post(`${API_BASE_URL}/register`, patientData)
}

/**
 * 获取排班列表
 * @param {string} date - 日期 (YYYY-MM-DD)
 * @param {number} deptId - 科室ID（可选）
 * @returns {Promise}
 */
export const getSchedules = (date = '', deptId = '') => {
  return axios.get(`${API_BASE_URL}/schedules`, {
    params: { date, dept_id: deptId }
  })
}

/**
 * 患者挂号
 * @param {number} patientId - 患者ID
 * @param {number} scheduleId - 排班ID
 * @param {number} waitingRoomId - 候诊室ID
 * @returns {Promise}
 */
export const registerAppointment = (patientId, scheduleId, waitingRoomId) => {
  return axios.post(`${API_BASE_URL}/register-appointment`, {
    patient_id: patientId,
    schedule_id: scheduleId,
    waiting_room_id: waitingRoomId
  })
}

/**
 * 获取我的挂号记录
 * @param {number} patientId - 患者ID
 * @returns {Promise}
 */
export const getMyRegistrations = (patientId) => {
  return axios.get(`${API_BASE_URL}/my-registrations/${patientId}`)
}

/**
 * 获取我的病历记录
 * @param {number} patientId - 患者ID
 * @returns {Promise}
 */
export const getMyRecords = (patientId) => {
  return axios.get(`${API_BASE_URL}/my-records/${patientId}`)
}

/**
 * 获取患者个人信息
 * @param {number} patientId - 患者ID
 * @returns {Promise}
 */
export const getProfile = (patientId) => {
  return axios.get(`${API_BASE_URL}/profile/${patientId}`)
}

/**
 * 修改患者个人信息
 * @param {number} patientId - 患者ID
 * @param {Object} profileData - 个人信息
 * @returns {Promise}
 */
export const updateProfile = (patientId, profileData) => {
  return axios.put(`${API_BASE_URL}/profile/${patientId}`, profileData)
}

/**
 * 修改密码
 * @param {number} patientId - 患者ID
 * @param {string} oldPassword - 旧密码
 * @param {string} newPassword - 新密码
 * @returns {Promise}
 */
export const changePassword = (patientId, oldPassword, newPassword) => {
  return axios.post(`${API_BASE_URL}/change-password/${patientId}`, {
    old_password: oldPassword,
    new_password: newPassword
  })
}

/**
 * 获取科室列表
 * @returns {Promise}
 */
export const getDepartments = () => {
  return axios.get(`${API_BASE_URL}/departments`)
}

/**
 * 获取候诊室列表
 * @returns {Promise}
 */
export const getWaitingRooms = () => {
  return axios.get(`${API_BASE_URL}/waiting-rooms`)
}

/**
 * 获取候诊室当前叫号信息
 * @param {number} waitingRoomId - 候诊室ID
 * @returns {Promise}
 */
export const getCurrentCalling = (waitingRoomId) => {
  return axios.get(`${API_BASE_URL}/waiting-room/${waitingRoomId}/current-calling`)
}

export default {
  register,
  getSchedules,
  registerAppointment,
  getMyRegistrations,
  getMyRecords,
  getProfile,
  updateProfile,
  changePassword,
  getDepartments,
  getWaitingRooms,
  getCurrentCalling
}



