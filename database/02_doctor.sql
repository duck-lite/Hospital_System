/*
 File Name             : 02_doctor.sql
 Description           : 医生工作站子系统：科室、医生、诊室、医学影像(AI核心)
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 科室表 (Department)
-- ----------------------------
DROP TABLE IF EXISTS `department`;
CREATE TABLE `department` (
  `dept_id` int NOT NULL AUTO_INCREMENT COMMENT '科室ID',
  `dept_name` varchar(50) NOT NULL COMMENT '科室名称',
  `description` text COMMENT '科室简介',
  PRIMARY KEY (`dept_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='医院科室表';

-- 预置数据
INSERT INTO `department` (`dept_name`, `description`) VALUES 
('放射科', '负责X光、CT、MRI等医学影像诊断，配备AI辅助分析系统'),
('内科', '普通内科及呼吸、消化等专科诊疗'),
('外科', '普通外科及创伤、骨科手术');

-- ----------------------------
-- 2. 诊室表 (ConsultationRoom)
-- ----------------------------
DROP TABLE IF EXISTS `consultation_room`;
CREATE TABLE `consultation_room` (
  `room_id` int NOT NULL AUTO_INCREMENT COMMENT '诊室ID',
  `room_number` varchar(20) NOT NULL COMMENT '房间号(如302室)',
  `equipment` text COMMENT '设备配置描述(如:配有B超机, 高性能AI工作站)',
  PRIMARY KEY (`room_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='诊室资源表';

-- 预置数据
INSERT INTO `consultation_room` (`room_number`, `equipment`) VALUES 
('301室', '普通听诊设备, 电子血压计'),
('405室', '高性能工作站(RTX4090), 阅片专用显示器');

-- ----------------------------
-- 3. 医生表 (Doctor)
-- 核心实体
-- ----------------------------
DROP TABLE IF EXISTS `doctor`;
CREATE TABLE `doctor` (
  `doctor_id` int NOT NULL AUTO_INCREMENT COMMENT '医生ID',
  `name` varchar(50) NOT NULL COMMENT '姓名',
  `gender` enum('男','女') NOT NULL COMMENT '性别',
  `dept_id` int NOT NULL COMMENT '所属科室ID',
  `title` enum('主任医师','副主任医师','主治医师','住院医师') NOT NULL COMMENT '职称',
  `education` enum('本科','硕士','博士','博士后') DEFAULT '博士' COMMENT '学历',
  `specialty` text COMMENT '专业擅长',
  `reg_fee` decimal(10,2) NOT NULL DEFAULT '0.00' COMMENT '挂号费',
  `password` varchar(255) NOT NULL COMMENT '登录密码(>=6位)',
  `status` tinyint(1) DEFAULT 1 COMMENT '账号状态: 1正常, 0冻结',
  PRIMARY KEY (`doctor_id`),
  KEY `idx_dept_id` (`dept_id`),
  CONSTRAINT `fk_doctor_dept` FOREIGN KEY (`dept_id`) REFERENCES `department` (`dept_id`),
  CONSTRAINT `chk_doctor_pwd` CHECK (char_length(`password`) >= 6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='医生信息表';

-- 预置数据 (测试账号：用户ID 1，密码 123456)
-- 假设 Dept ID 1 是放射科
INSERT INTO `doctor` 
(`name`, `gender`, `dept_id`, `title`, `education`, `specialty`, `reg_fee`, `password`) 
VALUES 
('徐医生', '男', 1, '主任医师', '博士', '医学影像深度学习分析, 肺结节诊断', 50.00, '123456');

-- ----------------------------
-- 4. 医学影像表 (MedicalImaging)
-- 存储原始图与 AI 分割结果
-- ----------------------------
DROP TABLE IF EXISTS `medical_imaging`;
CREATE TABLE `medical_imaging` (
  `image_id` int NOT NULL AUTO_INCREMENT COMMENT '影像ID',
  `record_id` int NOT NULL COMMENT '关联病历ID (来自01_patient)',
  `image_type` enum('2D-CT','2D-XRay','3D-MRT') NOT NULL COMMENT '影像类型',
  `file_path` varchar(255) NOT NULL COMMENT '原始影像文件路径',
  `ai_result_path` varchar(255) DEFAULT NULL COMMENT 'AI分割结果(Mask)路径',
  `confidence` float DEFAULT NULL COMMENT 'AI置信度(0.00-1.00)',
  `completeness` text COMMENT '用户定义的完整性描述',
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP COMMENT '上传/分析时间',
  PRIMARY KEY (`image_id`),
  KEY `idx_img_record` (`record_id`),
  -- 约束：置信度必须在0-1之间
  CONSTRAINT `chk_confidence` CHECK (`confidence` BETWEEN 0.00 AND 1.00),
  -- 外键关联病历 (注意：MedicalRecord表在01文件中定义)
  CONSTRAINT `fk_img_record` FOREIGN KEY (`record_id`) REFERENCES `medical_record` (`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='医学影像与AI分析表';

SET FOREIGN_KEY_CHECKS = 1;