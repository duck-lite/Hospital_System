/*
 Navicat MySQL Data Transfer
 Source Database       : hospital_system
 Target Server Type    : MySQL
 File Name             : 00_base.sql
 Description           : 基础架构：角色、权限、管理员
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 系统角色表 (SysRole)
-- 用于区分：管理员、医生、患者
-- ----------------------------
DROP TABLE IF EXISTS `sys_role`;
CREATE TABLE `sys_role` (
  `role_id` int NOT NULL AUTO_INCREMENT,
  `role_name` varchar(20) NOT NULL COMMENT '角色名称: admin, doctor, patient',
  `description` varchar(100) DEFAULT NULL COMMENT '角色描述',
  PRIMARY KEY (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统角色表';

-- 预置数据：写入三个基本角色
INSERT INTO `sys_role` (`role_name`, `description`) VALUES 
('admin', '系统管理员'),
('doctor', '医务人员'),
('patient', '就诊患者');

-- ----------------------------
-- 2. 系统管理员表 (SysAdmin)
-- 注意：医生和患者有各自的表，此表仅用于后台管理人员
-- ----------------------------
DROP TABLE IF EXISTS `sys_admin`;
CREATE TABLE `sys_admin` (
  `admin_id` int NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL COMMENT '管理员账号',
  `password` varchar(255) NOT NULL COMMENT '加密存储的密码',
  `role_id` int DEFAULT 1 COMMENT '默认关联admin角色',
  `created_at` timestamp DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`admin_id`),
  UNIQUE KEY `uk_username` (`username`),
  CONSTRAINT `fk_admin_role` FOREIGN KEY (`role_id`) REFERENCES `sys_role` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统管理员表';

-- 预置超级管理员 (默认密码建议设为 123456，生产环境需修改)
INSERT INTO `sys_admin` (`username`, `password`) VALUES ('admin', '123456');

SET FOREIGN_KEY_CHECKS = 1;