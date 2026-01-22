# Bug修复：候诊室分配错误

## 🐛 问题描述

### 现象
- **张三**挂了**内科**的号
- 但是在挂号管理页面显示候诊室为**放射科候诊厅**
- 所有患者无论挂哪个科室的号，都被分配到同一个候诊室

### 数据库状态
根据 `waiting_room` 表：
- `waiting_room_id=1`: 放射科候诊厅
- `waiting_room_id=2`: 内科候诊厅

### 预期行为
- 挂**内科**的号 → 应该分配到**内科候诊厅**（waiting_room_id=2）
- 挂**放射科**的号 → 应该分配到**放射科候诊厅**（waiting_room_id=1）

## 🔍 根本原因

### 问题代码位置
**文件**: `client/src/views/Patient/PatientHome.vue`

**函数**: `handleScheduleConfirm()`

```javascript
// 确认选择的排班并挂号
const handleScheduleConfirm = async () => {
  // ...
  
  try {
    // 选择候诊室（简化处理，选择第一个）❌
    if (waitingRooms.value.length === 0) {
      await fetchWaitingRooms()
    }
    
    if (waitingRooms.value.length === 0) {
      ElMessage.error('暂无可用候诊室')
      return
    }

    const waitingRoomId = waitingRooms.value[0].waiting_room_id  // ❌ 硬编码选择第一个候诊室
    
    // 调用挂号API
    const response = await registerAppointment(
      userId.value,
      selectedScheduleId.value,
      waitingRoomId  // ❌ 所有患者都分配到同一个候诊室
    )
    // ...
  }
}
```

### 问题分析

1. **硬编码选择第一个候诊室**
   - 代码中使用 `waitingRooms.value[0].waiting_room_id`
   - 无论患者挂哪个科室的号，都分配到第一个候诊室
   - 第一个候诊室恰好是"放射科候诊厅"（waiting_room_id=1）

2. **缺少科室与候诊室的映射逻辑**
   - 没有根据科室名称来匹配对应的候诊室
   - 候诊室应该与科室相关联

3. **数据库设计问题**
   - `waiting_room` 表没有 `dept_id` 字段
   - 无法直接通过外键关联科室和候诊室
   - 只能通过名称匹配

## ✅ 修复方案

### 方案：通过名称匹配候诊室

由于数据库设计中候诊室表没有直接关联科室ID，我们采用**名称匹配**的方式：

**修复后的代码**:

```javascript
// 确认选择的排班并挂号
const handleScheduleConfirm = async () => {
  if (!selectedScheduleId.value) {
    ElMessage.warning('请选择一个排班')
    return
  }

  try {
    // 获取候诊室列表
    if (waitingRooms.value.length === 0) {
      await fetchWaitingRooms()
    }
    
    if (waitingRooms.value.length === 0) {
      ElMessage.error('暂无可用候诊室')
      return
    }

    // ✅ 根据科室名称匹配候诊室
    // 查找选中的排班信息
    const selectedSchedule = availableSchedules.value.find(s => s.schedule_id === selectedScheduleId.value)
    
    if (!selectedSchedule) {
      ElMessage.error('未找到排班信息')
      return
    }
    
    // 根据科室名称匹配候诊室
    // 例如：内科 -> 内科候诊厅，放射科 -> 放射科候诊厅
    let waitingRoomId = null
    const deptName = selectedSchedule.dept_name
    
    // ✅ 尝试精确匹配（候诊室名称包含科室名称）
    const matchedRoom = waitingRooms.value.find(room => 
      room.room_name.includes(deptName)
    )
    
    if (matchedRoom) {
      waitingRoomId = matchedRoom.waiting_room_id
    } else {
      // 如果没有匹配的候诊室，使用默认候诊室（第一个）
      waitingRoomId = waitingRooms.value[0].waiting_room_id
      console.warn(`未找到科室 ${deptName} 对应的候诊室，使用默认候诊室`)
    }

    // 调用挂号API
    const response = await registerAppointment(
      userId.value,
      selectedScheduleId.value,
      waitingRoomId  // ✅ 使用匹配的候诊室ID
    )
    // ...
  }
}
```

### 匹配逻辑说明

1. **获取选中排班的科室名称**
   - 从 `selectedSchedule.dept_name` 获取科室名称（如"内科"）

2. **在候诊室列表中查找匹配项**
   - 使用 `room.room_name.includes(deptName)` 进行模糊匹配
   - 例如："内科" 匹配 "内科候诊厅"

3. **匹配结果**
   - 如果找到匹配的候诊室，使用该候诊室ID
   - 如果没有找到，使用默认候诊室（第一个）并输出警告

### 匹配示例

| 科室名称 | 候诊室名称 | 匹配结果 | waiting_room_id |
|---------|-----------|---------|-----------------|
| 内科 | 内科候诊厅 | ✅ 匹配 | 2 |
| 放射科 | 放射科候诊厅 | ✅ 匹配 | 1 |
| 外科 | 内科候诊厅 | ❌ 不匹配 | 使用默认 |

## 🧪 测试验证

### 测试步骤

1. **启动前端服务器**
```bash
cd client
npm run dev
```

2. **测试内科挂号**
   - 登录患者账号（张三）
   - 选择"内科"科室
   - 选择张医生的排班
   - 确认挂号
   - **预期结果**：候诊室应该显示"内科候诊厅"

3. **测试放射科挂号**
   - 登录另一个患者账号（李四）
   - 选择"放射科"科室
   - 选择徐医生的排班
   - 确认挂号
   - **预期结果**：候诊室应该显示"放射科候诊厅"

4. **验证数据库**
```sql
-- 查看挂号记录的候诊室分配
SELECT 
    r.reg_id,
    p.name AS patient_name,
    d.dept_name,
    w.room_name AS waiting_room,
    r.queue_number,
    r.status
FROM registration r
JOIN patient p ON r.patient_id = p.patient_id
JOIN schedule s ON r.schedule_id = s.schedule_id
JOIN department d ON s.dept_id = d.dept_id
JOIN waiting_room w ON r.waiting_room_id = w.waiting_room_id
ORDER BY r.reg_time DESC;
```

**预期结果**：
- 张三（内科）→ 内科候诊厅
- 李四（放射科）→ 放射科候诊厅

## 📊 修复前后对比

### 修复前：
| 患者 | 挂号科室 | 分配的候诊室 | 正确性 |
|-----|---------|------------|-------|
| 张三 | 内科 | 放射科候诊厅 | ❌ 错误 |
| 李四 | 放射科 | 放射科候诊厅 | ✅ 正确（碰巧） |
| 王五 | 外科 | 放射科候诊厅 | ❌ 错误 |

### 修复后：
| 患者 | 挂号科室 | 分配的候诊室 | 正确性 |
|-----|---------|------------|-------|
| 张三 | 内科 | 内科候诊厅 | ✅ 正确 |
| 李四 | 放射科 | 放射科候诊厅 | ✅ 正确 |
| 王五 | 外科 | 默认候诊室 | ⚠️ 需要添加外科候诊厅 |

## 🔄 后续优化建议

### 1. 数据库设计优化（推荐）

**方案A：在候诊室表中添加科室关联**

```sql
-- 修改 waiting_room 表，添加 dept_id 字段
ALTER TABLE waiting_room 
ADD COLUMN dept_id INT DEFAULT NULL COMMENT '关联科室ID（NULL表示通用候诊室）',
ADD CONSTRAINT fk_waiting_dept FOREIGN KEY (dept_id) REFERENCES department(dept_id);

-- 更新现有数据
UPDATE waiting_room SET dept_id = 1 WHERE room_name = '放射科候诊厅';
UPDATE waiting_room SET dept_id = 2 WHERE room_name = '内科候诊厅';
```

**优点**：
- 通过外键直接关联，更加规范
- 查询效率更高
- 避免名称匹配的不确定性

**方案B：创建科室-候诊室映射表**

```sql
-- 创建映射表（支持多对多关系）
CREATE TABLE dept_waiting_room_mapping (
  mapping_id INT AUTO_INCREMENT PRIMARY KEY,
  dept_id INT NOT NULL,
  waiting_room_id INT NOT NULL,
  FOREIGN KEY (dept_id) REFERENCES department(dept_id),
  FOREIGN KEY (waiting_room_id) REFERENCES waiting_room(waiting_room_id),
  UNIQUE KEY uk_dept_room (dept_id, waiting_room_id)
) COMMENT='科室-候诊室映射表';

-- 插入映射关系
INSERT INTO dept_waiting_room_mapping (dept_id, waiting_room_id) VALUES
(1, 1),  -- 放射科 -> 放射科候诊厅
(2, 2);  -- 内科 -> 内科候诊厅
```

**优点**：
- 支持一个科室对应多个候诊室
- 支持一个候诊室服务多个科室
- 更加灵活

### 2. 后端API优化

**修改挂号API，自动分配候诊室**：

```python
@patient_bp.route('/register-appointment', methods=['POST'])
def register_appointment():
    """
    患者挂号
    参数：patient_id, schedule_id
    注意：waiting_room_id 由后端自动分配，不再由前端传递
    """
    try:
        data = request.json
        patient_id = data.get('patient_id')
        schedule_id = data.get('schedule_id')
        
        # 获取排班信息
        schedule = Schedule.query.get(schedule_id)
        if not schedule:
            return jsonify({'error': 'Schedule not found'}), 404
        
        # 根据科室ID自动分配候诊室
        waiting_room = WaitingRoom.query.filter_by(dept_id=schedule.dept_id).first()
        
        if not waiting_room:
            # 如果没有专属候诊室，使用通用候诊室
            waiting_room = WaitingRoom.query.filter_by(dept_id=None).first()
        
        if not waiting_room:
            return jsonify({'error': 'No available waiting room'}), 404
        
        waiting_room_id = waiting_room.waiting_room_id
        
        # 创建挂号记录...
        # ...
```

**优点**：
- 前端不需要关心候诊室分配逻辑
- 业务逻辑集中在后端，更易维护
- 减少前后端耦合

### 3. 添加更多候诊室

**建议为每个科室配置专属候诊室**：

```sql
-- 添加更多候诊室
INSERT INTO waiting_room (room_name, location, max_capacity, dept_id) VALUES
('外科候诊厅', '门诊楼2F南侧', 150, 3),
('儿科候诊厅', '门诊楼4F西侧', 100, 4),
('眼科候诊厅', '门诊楼5F东侧', 80, 5),
('骨科候诊厅', '门诊楼2F北侧', 120, 6);
```

### 4. 前端优化

**显示候诊室信息**：

在挂号确认时，向用户显示将要分配的候诊室：

```javascript
ElMessageBox.confirm(
  `您将挂号：${selectedSchedule.doctor_name} 医生\n候诊室：${matchedRoom.room_name}\n位置：${matchedRoom.location}`,
  '确认挂号',
  {
    confirmButtonText: '确认',
    cancelButtonText: '取消',
    type: 'info'
  }
).then(() => {
  // 执行挂号...
})
```

## 🎯 关键要点

### 1. 业务逻辑的正确性
- 候诊室分配应该与科室相关联
- 不能简单地使用默认值或硬编码

### 2. 数据库设计的重要性
- 合理的数据库设计可以避免很多业务逻辑问题
- 应该通过外键关联而不是名称匹配

### 3. 前后端职责划分
- 复杂的业务逻辑应该放在后端
- 前端只负责展示和用户交互

### 4. 容错处理
- 当找不到匹配的候诊室时，应该有降级方案
- 输出警告日志，便于排查问题

## 📝 修改文件清单

### 前端修改：
- ✅ `client/src/views/Patient/PatientHome.vue` - 修改 `handleScheduleConfirm()` 函数，添加候诊室匹配逻辑

### 建议的后续修改：
- 📋 `database/03_admin.sql` - 添加 `dept_id` 字段到 `waiting_room` 表
- 📋 `server/app/blueprints/patient.py` - 修改挂号API，后端自动分配候诊室
- 📋 `database/init.sql` - 为每个科室添加专属候诊室

## ✅ 修复完成

现在：
- ✅ 挂内科的号 → 分配到内科候诊厅
- ✅ 挂放射科的号 → 分配到放射科候诊厅
- ✅ 候诊室与科室正确匹配
- ✅ 如果没有匹配的候诊室，使用默认候诊室并输出警告

---

**修复日期**: 2026-01-21  
**修复人员**: AI Assistant  
**影响范围**: 患者挂号功能 - 候诊室分配逻辑  
**优先级**: 高（影响用户体验和业务流程）



