/*
 File Name             : init.sql
 Description           : 数据库初始化入口脚本
 Usage                 : source /path/to/database/init.sql
*/

-- 1. 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS `hospital_system` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE `hospital_system`;

-- 2. 依次执行子SQL文件
-- 注意：如果是使用 Navicat 等图形化工具，请直接依次运行 00->01->02->03 文件
-- 因为图形化工具不支持 source 相对路径指令，以下命令仅供参考或命令行使用

-- source ./00_base.sql;
-- source ./01_patient.sql;
-- source ./02_doctor.sql;
-- source ./03_admin.sql;

-- 确认所有表已创建
SHOW TABLES;