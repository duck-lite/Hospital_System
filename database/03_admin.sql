/*
 File Name             : 03_admin.sql
 Description           : 管理与调度子系统：候诊室、排班、挂号、分诊
 Author                : 洪澍雨 (Designed by Team Lead)
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 候诊室表 (WaitingRoom)
-- ----------------------------
DROP TABLE IF EXISTS `waiting_room`;
CREATE TABLE `waiting_room` (
  `waiting_room_id` int NOT NULL AUTO_INCREMENT COMMENT '候诊室ID',
  `room_name` varchar(50) NOT NULL COMMENT '候诊区名称(如:内科综合候诊厅)',
  `location` varchar(100) DEFAULT NULL COMMENT '地理位置',
  `max_capacity` int DEFAULT 100 COMMENT '最大容纳人数',
  PRIMARY KEY (`waiting_room_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='候诊室/分诊台资源';

-- 预置数据
INSERT INTO `waiting_room` (`room_name`, `location`, `max_capacity`) VALUES 
('放射科候诊厅', '门诊楼1F东侧', 50),
('内科候诊厅', '门诊楼3F北侧', 200);

-- ----------------------------
-- 2. 医生排班表 (Schedule)
-- 核心表：连接医生、科室与诊室
-- ----------------------------
DROP TABLE IF EXISTS `schedule`;
CREATE TABLE `schedule` (
  `schedule_id` int NOT NULL AUTO_INCREMENT COMMENT '排班ID',
  `dept_id` int NOT NULL COMMENT '科室ID',
  `doctor_id` int NOT NULL COMMENT '医生ID',
  `room_id` int NOT NULL COMMENT '诊室ID (在那间屋子坐诊)',
  `work_date` date NOT NULL COMMENT '出诊日期',
  `shift_type` enum('上午','下午','晚间') NOT NULL COMMENT '出诊时段',
  `total_quota` int NOT NULL DEFAULT 30 COMMENT '号源总数',
  `left_quota` int NOT NULL DEFAULT 30 COMMENT '剩余号源数',
  `status` tinyint(1) DEFAULT 1 COMMENT '状态: 1正常, 0停诊',
  PRIMARY KEY (`schedule_id`),
  KEY `idx_schedule_date` (`work_date`),
  KEY `idx_schedule_doc` (`doctor_id`),
  -- 约束：同一个医生在同一天的同一时段只能排一次
  UNIQUE KEY `uk_doc_schedule` (`doctor_id`, `work_date`, `shift_type`),
  CONSTRAINT `fk_sch_dept` FOREIGN KEY (`dept_id`) REFERENCES `department` (`dept_id`),
  CONSTRAINT `fk_sch_doc` FOREIGN KEY (`doctor_id`) REFERENCES `doctor` (`doctor_id`),
  CONSTRAINT `fk_sch_room` FOREIGN KEY (`room_id`) REFERENCES `consultation_room` (`room_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='医生排班表';

-- 预置数据：给徐医生排一个今天的班
INSERT INTO `schedule` 
(`dept_id`, `doctor_id`, `room_id`, `work_date`, `shift_type`, `total_quota`, `left_quota`) 
VALUES 
(1, 1, 2, CURDATE(), '上午', 30, 30);

-- ----------------------------
-- 3. 挂号单表 (Registration)
-- 核心业务流：患者 -> 候诊室
-- ----------------------------
DROP TABLE IF EXISTS `registration`;
CREATE TABLE `registration` (
  `reg_id` int NOT NULL AUTO_INCREMENT COMMENT '挂号单ID',
  `patient_id` int NOT NULL COMMENT '患者ID',
  `schedule_id` int NOT NULL COMMENT '关联排班ID (从这里可知挂的哪个医生)',
  `waiting_room_id` int NOT NULL COMMENT '分配的候诊室ID',
  `reg_time` timestamp DEFAULT CURRENT_TIMESTAMP COMMENT '挂号时间',
  `queue_number` varchar(10) NOT NULL COMMENT '排队序号(如 A001)',
  `status` enum('待诊','复诊','就诊中','已完成','已退号','已过期') NOT NULL DEFAULT '待诊' COMMENT '当前状态',
  PRIMARY KEY (`reg_id`),
  KEY `idx_reg_patient` (`patient_id`),
  KEY `idx_reg_schedule` (`schedule_id`),
  CONSTRAINT `fk_reg_patient` FOREIGN KEY (`patient_id`) REFERENCES `patient` (`patient_id`),
  CONSTRAINT `fk_reg_schedule` FOREIGN KEY (`schedule_id`) REFERENCES `schedule` (`schedule_id`),
  CONSTRAINT `fk_reg_waitroom` FOREIGN KEY (`waiting_room_id`) REFERENCES `waiting_room` (`waiting_room_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='患者挂号记录';

-- ----------------------------
-- 4. 候诊分诊记录表 (TriageRecord)
-- 复杂三元关系：排队叫号逻辑
-- ----------------------------
DROP TABLE IF EXISTS `triage_record`;
CREATE TABLE `triage_record` (
  `triage_id` int NOT NULL AUTO_INCREMENT COMMENT '分诊记录ID',
  `patient_id` int NOT NULL,
  `waiting_room_id` int NOT NULL COMMENT '所在候诊室',
  `room_id` int NOT NULL COMMENT '被分配到的诊室',
  `triage_time` timestamp DEFAULT CURRENT_TIMESTAMP COMMENT '分诊时间',
  `call_status` enum('正在呼叫','过号','已进入') NOT NULL DEFAULT '正在呼叫',
  `est_wait_time` int DEFAULT 0 COMMENT '预计等待时间(分钟)',
  PRIMARY KEY (`triage_id`),
  CONSTRAINT `fk_triage_pat` FOREIGN KEY (`patient_id`) REFERENCES `patient` (`patient_id`),
  CONSTRAINT `fk_triage_wait` FOREIGN KEY (`waiting_room_id`) REFERENCES `waiting_room` (`waiting_room_id`),
  CONSTRAINT `fk_triage_room` FOREIGN KEY (`room_id`) REFERENCES `consultation_room` (`room_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='排队叫号/分诊记录';

SET FOREIGN_KEY_CHECKS = 1;