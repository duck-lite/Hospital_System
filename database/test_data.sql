-- ============================================
-- 测试数据插入脚本
-- 用于测试登录注册和患者模块
-- ============================================

SET NAMES utf8mb4;

-- ============================================
-- 1. 插入管理员测试数据
-- ============================================
-- 密码: 123456 (可以是明文或SHA256加密)
-- 注意：使用 sys_admin 表，字段为 username 而不是 name
INSERT INTO `admin` (`username`, `password`, `role_id`) VALUES
('admin', '123456', 1),
('admin2', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1);

-- 确保角色表有数据
INSERT IGNORE INTO `sys_role` (`role_id`, `role_name`, `description`) VALUES 
(1, 'admin', '系统管理员'),
(2, 'doctor', '医务人员'),
(3, 'patient', '就诊患者');

-- ============================================
-- 2. 插入科室测试数据（如果还没有）
-- ============================================
INSERT IGNORE INTO `department` (`dept_id`, `dept_name`, `description`) VALUES 
(1, '内科', '内科综合诊疗'),
(2, '外科', '外科手术及治疗'),
(3, '儿科', '儿童疾病诊疗'),
(4, '眼科', '眼科疾病诊疗'),
(5, '骨科', '骨科疾病诊疗'),
(6, '皮肤科', '皮肤疾病诊疗');

-- ============================================
-- 3. 插入医生测试数据
-- ============================================
-- 密码: 123456 (SHA256加密后)
INSERT IGNORE INTO `doctor` (`doctor_id`, `name`, `gender`, `dept_id`, `title`, `education`, `specialty`, `reg_fee`, `password`, `status`) VALUES 
(1, '张医生', '男', 1, '主任医师', '博士', '心血管疾病', 50.00, '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1),
(2, '李医生', '女', 1, '副主任医师', '硕士', '呼吸系统疾病', 40.00, '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1),
(3, '王医生', '男', 2, '主治医师', '博士', '普外科', 45.00, '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1),
(4, '赵医生', '女', 3, '主任医师', '博士', '儿童呼吸道疾病', 55.00, '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1),
(5, '刘医生', '男', 4, '副主任医师', '硕士', '白内障、青光眼', 50.00, '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1);

-- ============================================
-- 4. 插入诊室测试数据（如果还没有）
-- ============================================
INSERT IGNORE INTO `consultation_room` (`room_id`, `room_number`, `equipment`) VALUES 
(1, '101', '基础诊疗设备'),
(2, '102', '心电图机'),
(3, '201', '手术设备'),
(4, '301', '儿科专用设备'),
(5, '401', '眼科检查设备');

-- ============================================
-- 5. 插入候诊室测试数据（如果还没有）
-- ============================================
INSERT IGNORE INTO `waiting_room` (`waiting_room_id`, `room_name`, `location`, `max_capacity`) VALUES 
(1, '内科候诊厅', '门诊楼3F北侧', 200),
(2, '外科候诊厅', '门诊楼3F南侧', 150),
(3, '儿科候诊厅', '门诊楼4F', 100),
(4, '眼科候诊厅', '门诊楼5F', 80);

-- ============================================
-- 6. 插入排班测试数据（今天和明天）
-- ============================================
-- 清除旧的排班数据
DELETE FROM `schedule` WHERE `work_date` < CURDATE();

-- 今天的排班
INSERT INTO `schedule` (`dept_id`, `doctor_id`, `room_id`, `work_date`, `shift_type`, `total_quota`, `left_quota`, `status`) VALUES 
(1, 1, 1, CURDATE(), '上午', 30, 30, 1),
(1, 2, 2, CURDATE(), '上午', 25, 25, 1),
(1, 1, 1, CURDATE(), '下午', 30, 30, 1),
(2, 3, 3, CURDATE(), '上午', 20, 20, 1),
(2, 3, 3, CURDATE(), '下午', 20, 20, 1),
(3, 4, 4, CURDATE(), '上午', 35, 35, 1),
(3, 4, 4, CURDATE(), '下午', 35, 35, 1),
(4, 5, 5, CURDATE(), '上午', 25, 25, 1),
(4, 5, 5, CURDATE(), '下午', 25, 25, 1);

-- 明天的排班
INSERT INTO `schedule` (`dept_id`, `doctor_id`, `room_id`, `work_date`, `shift_type`, `total_quota`, `left_quota`, `status`) VALUES 
(1, 1, 1, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '上午', 30, 30, 1),
(1, 2, 2, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '上午', 25, 25, 1),
(2, 3, 3, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '上午', 20, 20, 1),
(3, 4, 4, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '上午', 35, 35, 1),
(4, 5, 5, DATE_ADD(CURDATE(), INTERVAL 1 DAY), '上午', 25, 25, 1);

-- ============================================
-- 7. 插入测试患者数据（可选）
-- ============================================
-- 密码: 123456 (SHA256加密后)
-- 注意：如果通过前端注册，这部分可以跳过
INSERT IGNORE INTO `patient` (`patient_id`, `name`, `gender`, `id_card`, `phone`, `password`, `birth_date`, `status`) VALUES 
(1, '测试患者1', '男', '110101199001011111', '13800138001', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '1990-01-01', 1),
(2, '测试患者2', '女', '110101199002022222', '13800138002', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', '1990-02-02', 1);

-- ============================================
-- 完成
-- ============================================
SELECT '测试数据插入完成！' AS message;

-- 验证数据
SELECT '科室数量：' AS info, COUNT(*) AS count FROM department
UNION ALL
SELECT '医生数量：', COUNT(*) FROM doctor
UNION ALL
SELECT '诊室数量：', COUNT(*) FROM consultation_room
UNION ALL
SELECT '候诊室数量：', COUNT(*) FROM waiting_room
UNION ALL
SELECT '今日排班数量：', COUNT(*) FROM schedule WHERE work_date = CURDATE()
UNION ALL
SELECT '管理员数量：', COUNT(*) FROM sys_admin
UNION ALL
SELECT '测试患者数量：', COUNT(*) FROM patient;

