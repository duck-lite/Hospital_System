/**
 * Auth API
 * 登录认证相关的API接口
 */

import axios from 'axios'

const API_BASE_URL = 'http://localhost:5000/api/auth'

/**
 * 统一登录接口
 * @param {string} username - 用户名（患者：手机号/身份证；医生/管理员：工号）
 * @param {string} password - 密码
 * @param {string} role - 角色 (patient/doctor/admin)
 * @returns {Promise}
 */
export const login = (username, password, role) => {
  return axios.post(`${API_BASE_URL}/login`, {
    username,
    password,
    role
  })
}

/**
 * 患者登录
 * @param {string} username - 手机号或身份证号
 * @param {string} password - 密码
 * @returns {Promise}
 */
export const patientLogin = (username, password) => {
  return axios.post(`${API_BASE_URL}/login/patient`, {
    username,
    password
  })
}

/**
 * 医生登录
 * @param {string} username - 工号
 * @param {string} password - 密码
 * @returns {Promise}
 */
export const doctorLogin = (username, password) => {
  return axios.post(`${API_BASE_URL}/login/doctor`, {
    username,
    password
  })
}

/**
 * 管理员登录
 * @param {string} username - 工号
 * @param {string} password - 密码
 * @returns {Promise}
 */
export const adminLogin = (username, password) => {
  return axios.post(`${API_BASE_URL}/login/admin`, {
    username,
    password
  })
}

/**
 * 检查用户名是否存在
 * @param {string} username - 用户名
 * @param {string} type - 类型 (phone/id_card)
 * @returns {Promise}
 */
export const checkUsername = (username, type) => {
  return axios.post(`${API_BASE_URL}/check-username`, {
    username,
    type
  })
}

export default {
  login,
  patientLogin,
  doctorLogin,
  adminLogin,
  checkUsername
}






