/*
 File Name             : 01_patient.sql
 Description           : 患者服务子系统：患者档案、病历记录
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 患者表 (Patient)
-- ----------------------------
DROP TABLE IF EXISTS `patient`;
CREATE TABLE `patient` (
  `patient_id` int NOT NULL AUTO_INCREMENT COMMENT '患者ID',
  `name` varchar(50) NOT NULL COMMENT '真实姓名',
  `gender` enum('男','女') NOT NULL COMMENT '性别',
  `id_card` varchar(18) NOT NULL COMMENT '身份证号(实名认证)',
  `phone` varchar(11) NOT NULL COMMENT '联系电话',
  `password` varchar(255) NOT NULL COMMENT '登录密码(需>=6位)',
  `birth_date` date DEFAULT NULL COMMENT '出生日期',
  `reg_time` timestamp DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  `status` tinyint(1) DEFAULT 1 COMMENT '账号状态: 1正常, 0冻结',
  PRIMARY KEY (`patient_id`),
  UNIQUE KEY `uk_id_card` (`id_card`),
  UNIQUE KEY `uk_phone` (`phone`),
  -- 约束：密码长度至少6位 (MySQL 8.0.16+ 支持 check)
  CONSTRAINT `chk_patient_pwd` CHECK (char_length(`password`) >= 6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='患者信息表';

-- ----------------------------
-- 2. 病历表 (MedicalRecord)
-- 核心表：连接患者与医生，也是你 AI 影像的父表
-- ----------------------------
DROP TABLE IF EXISTS `medical_record`;
CREATE TABLE `medical_record` (
  `record_id` int NOT NULL AUTO_INCREMENT COMMENT '病历ID',
  `patient_id` int NOT NULL COMMENT '所属患者ID',
  `doctor_id` int DEFAULT NULL COMMENT '接诊医生ID (关联02_doctor表)',
  `chief_complaint` text COMMENT '主诉 (User Prompt: 主诉)',
  `present_illness` text COMMENT '现病史',
  `diagnosis` text COMMENT '初步诊断',
  `prescription` text COMMENT '处方内容',
  `create_time` timestamp DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间(就诊时间)',
  PRIMARY KEY (`record_id`),
  KEY `idx_patient_id` (`patient_id`),
  KEY `idx_doctor_id` (`doctor_id`),
  -- 外键关联患者
  CONSTRAINT `fk_record_patient` FOREIGN KEY (`patient_id`) REFERENCES `patient` (`patient_id`) ON DELETE CASCADE
  -- 注意：这里定义了关联 Doctor 的外键，即使 Doctor 表此时还没创建，因为 SET FOREIGN_KEY_CHECKS = 0 也可以通过
  -- CONSTRAINT `fk_record_doctor` FOREIGN KEY (`doctor_id`) REFERENCES `doctor` (`doctor_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='电子病历表';

SET FOREIGN_KEY_CHECKS = 1;