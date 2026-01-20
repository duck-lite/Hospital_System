# Admin API 文档

管理员模块的所有后端API接口说明

**基础URL**: `http://localhost:5000/api/admin`

---

## 📊 1. Dashboard API - 数据总览

### 1.1 获取仪表盘统计数据

**接口**: `GET /dashboard/stats`

**描述**: 获取今日挂号数、候诊人数、已完成数、在岗医生数

**响应示例**:
```json
{
  "todayRegistrations": 45,
  "waitingPatients": 12,
  "completedToday": 33,
  "onDutyDoctors": 8
}
```

---

### 1.2 获取候诊室实时状态

**接口**: `GET /dashboard/waiting-rooms`

**描述**: 获取所有候诊室的当前人数、容量、占用率

**响应示例**:
```json
[
  {
    "waiting_room_id": 1,
    "room_name": "放射科候诊厅",
    "location": "门诊楼1F东侧",
    "current_count": 8,
    "max_capacity": 50
  }
]
```

---

### 1.3 获取今日排班概览

**接口**: `GET /dashboard/today-schedules`

**描述**: 获取今日所有排班信息及号源使用情况

**响应示例**:
```json
[
  {
    "schedule_id": 1,
    "doctor_name": "徐医生",
    "dept_name": "放射科",
    "room_number": "405室",
    "shift_type": "上午",
    "total_quota": 30,
    "left_quota": 15,
    "status": 1
  }
]
```

---

## 📝 2. Registration API - 挂号管理

### 2.1 获取挂号列表

**接口**: `GET /registrations`

**参数**:
- `patientName` (可选): 患者姓名（模糊搜索）
- `status` (可选): 挂号状态（待诊/就诊中/已完成/已退号）
- `date` (可选): 日期（格式：YYYY-MM-DD）
- `page` (可选): 页码，默认1
- `pageSize` (可选): 每页数量，默认10

**响应示例**:
```json
{
  "list": [
    {
      "reg_id": 1,
      "queue_number": "A001",
      "patient_id": 1,
      "patient_name": "张三",
      "patient_phone": "13800138001",
      "doctor_name": "徐医生",
      "dept_name": "放射科",
      "waiting_room_name": "放射科候诊厅",
      "shift_type": "上午",
      "reg_time": "2026-01-15 08:30:00",
      "status": "待诊",
      "schedule_id": 1,
      "waiting_room_id": 1
    }
  ],
  "total": 100,
  "page": 1,
  "pageSize": 10
}
```

---

### 2.2 新增挂号

**接口**: `POST /registrations`

**请求体**:
```json
{
  "patient_id": 1,
  "schedule_id": 1,
  "waiting_room_id": 1
}
```

**响应示例**:
```json
{
  "message": "Registration created successfully",
  "reg_id": 10,
  "queue_number": "A005"
}
```

**注意事项**:
- 会自动检查排班是否有剩余号源
- 会自动生成排队号码（如 A001, A002...）
- 会自动扣减排班的剩余号源

---

### 2.3 修改挂号

**接口**: `PUT /registrations/<reg_id>`

**请求体**:
```json
{
  "schedule_id": 2,
  "waiting_room_id": 2
}
```

**响应示例**:
```json
{
  "message": "Registration updated successfully"
}
```

**注意事项**:
- 只能修改状态为"待诊"的挂号
- 修改排班时会自动处理号源的恢复和扣减

---

### 2.4 退号

**接口**: `POST /registrations/<reg_id>/cancel`

**响应示例**:
```json
{
  "message": "Registration cancelled successfully"
}
```

**注意事项**:
- 只能退"待诊"状态的挂号
- 会自动恢复排班的剩余号源
- 挂号状态会变为"已退号"

---

## ⏰ 3. Waiting & Triage API - 候诊与分诊管理

### 3.1 获取候诊队列

**接口**: `GET /waiting/queue/<waiting_room_id>`

**描述**: 获取指定候诊室的候诊队列，按排队号排序

**响应示例**:
```json
[
  {
    "reg_id": 1,
    "queue_number": "A001",
    "patient_id": 1,
    "patient_name": "张三",
    "doctor_name": "徐医生",
    "room_number": "405室",
    "reg_time": "2026-01-15 08:30:00",
    "wait_time": 15,
    "status": "待诊",
    "call_status": "等待中"
  }
]
```

---

### 3.2 呼叫患者

**接口**: `POST /waiting/call`

**请求体**:
```json
{
  "reg_id": 1,
  "room_id": 2
}
```

**响应示例**:
```json
{
  "message": "Patient called successfully",
  "triage_id": 5
}
```

**注意事项**:
- 会创建或更新分诊记录，状态为"正在呼叫"
- 挂号状态会变为"就诊中"
- `room_id` 可选，如果不提供会从排班中获取

---

### 3.3 过号处理

**接口**: `POST /waiting/skip`

**请求体**:
```json
{
  "reg_id": 1
}
```

**响应示例**:
```json
{
  "message": "Patient skipped"
}
```

**注意事项**:
- 分诊记录状态会变为"过号"
- 挂号状态会变为"复诊"（可以重新排队）

---

### 3.4 确认进入诊室

**接口**: `POST /waiting/confirm-enter`

**请求体**:
```json
{
  "reg_id": 1
}
```

**响应示例**:
```json
{
  "message": "Patient entered consultation room"
}
```

**注意事项**:
- 分诊记录状态会变为"已进入"
- 挂号状态保持为"就诊中"（医生完成诊断后会改为"已完成"）

---

### 3.5 获取候诊室统计信息

**接口**: `GET /waiting/stats/<waiting_room_id>`

**描述**: 获取候诊人数、平均等待时间、今日完成数、过号人数

**响应示例**:
```json
{
  "waitingCount": 12,
  "avgWaitTime": 18,
  "completedToday": 33,
  "skippedCount": 2
}
```

---

## 📅 4. Schedule API - 排班管理

### 4.1 获取排班列表

**接口**: `GET /schedules`

**参数**:
- `date` (可选): 日期（格式：YYYY-MM-DD）
- `dept_id` (可选): 科室ID
- `page` (可选): 页码，默认1
- `pageSize` (可选): 每页数量，默认10

**响应示例**:
```json
{
  "list": [
    {
      "schedule_id": 1,
      "work_date": "2026-01-15",
      "shift_type": "上午",
      "doctor_id": 1,
      "doctor_name": "徐医生",
      "dept_id": 1,
      "dept_name": "放射科",
      "room_id": 2,
      "room_number": "405室",
      "total_quota": 30,
      "left_quota": 15,
      "status": 1
    }
  ],
  "total": 50,
  "page": 1,
  "pageSize": 10
}
```

---

### 4.2 新增排班

**接口**: `POST /schedules`

**请求体**:
```json
{
  "dept_id": 1,
  "doctor_id": 1,
  "room_id": 2,
  "work_date": "2026-01-20",
  "shift_type": "上午",
  "total_quota": 30
}
```

**响应示例**:
```json
{
  "message": "Schedule created successfully",
  "schedule_id": 10
}
```

**注意事项**:
- 会检查是否已存在相同的排班（同一医生、同一天、同一时段）
- `shift_type` 可选值：上午、下午、晚间
- `total_quota` 默认为30

---

### 4.3 修改排班

**接口**: `PUT /schedules/<schedule_id>`

**请求体**:
```json
{
  "dept_id": 1,
  "doctor_id": 1,
  "room_id": 2,
  "work_date": "2026-01-20",
  "shift_type": "下午",
  "total_quota": 40
}
```

**响应示例**:
```json
{
  "message": "Schedule updated successfully"
}
```

**注意事项**:
- 修改 `total_quota` 时会自动调整 `left_quota`
- 已使用的号源数量会保持不变

---

### 4.4 切换排班状态

**接口**: `POST /schedules/<schedule_id>/toggle-status`

**描述**: 切换排班状态（正常/停诊）

**响应示例**:
```json
{
  "message": "Schedule status toggled successfully",
  "status": 0
}
```

---

### 4.5 删除排班

**接口**: `DELETE /schedules/<schedule_id>`

**响应示例**:
```json
{
  "message": "Schedule deleted successfully"
}
```

**注意事项**:
- 只能删除没有挂号记录的排班
- 如果已有挂号记录，会返回409错误

---

## 🔧 5. 辅助数据API

### 5.1 获取患者列表

**接口**: `GET /patients`

**响应示例**:
```json
[
  {
    "patient_id": 1,
    "name": "张三",
    "phone": "13800138001",
    "gender": "男",
    "id_card": "110101199001011234"
  }
]
```

---

### 5.2 获取可用排班列表

**接口**: `GET /schedules/available`

**参数**:
- `date` (可选): 日期（格式：YYYY-MM-DD），默认今天

**描述**: 获取有剩余号源的排班列表

**响应示例**:
```json
[
  {
    "schedule_id": 1,
    "doctor_id": 1,
    "doctor_name": "徐医生",
    "dept_name": "放射科",
    "shift_type": "上午",
    "left_quota": 15,
    "work_date": "2026-01-15"
  }
]
```

---

### 5.3 获取候诊室列表

**接口**: `GET /waiting-rooms`

**响应示例**:
```json
[
  {
    "waiting_room_id": 1,
    "room_name": "放射科候诊厅",
    "location": "门诊楼1F东侧",
    "max_capacity": 50
  }
]
```

---

### 5.4 获取科室列表

**接口**: `GET /departments`

**响应示例**:
```json
[
  {
    "dept_id": 1,
    "dept_name": "放射科",
    "description": "医学影像诊断科室"
  }
]
```

---

### 5.5 获取医生列表

**接口**: `GET /doctors`

**参数**:
- `dept_id` (可选): 科室ID，用于筛选

**响应示例**:
```json
[
  {
    "doctor_id": 1,
    "name": "徐医生",
    "gender": "男",
    "dept_id": 1,
    "title": "主任医师",
    "education": "博士",
    "specialty": "CT影像诊断"
  }
]
```

---

### 5.6 获取诊室列表

**接口**: `GET /consultation-rooms`

**响应示例**:
```json
[
  {
    "room_id": 1,
    "room_number": "301室",
    "equipment": "配有B超机"
  }
]
```

---

## 📌 错误处理

所有API在发生错误时会返回以下格式：

```json
{
  "error": "错误描述信息"
}
```

常见HTTP状态码：
- `200`: 成功
- `201`: 创建成功
- `400`: 请求参数错误
- `404`: 资源不存在
- `409`: 冲突（如号源不足、重复排班等）
- `500`: 服务器内部错误

---

## 🚀 使用示例

### 完整的挂号流程

1. **获取可用排班**
```bash
GET /api/admin/schedules/available?date=2026-01-20
```

2. **获取患者列表**
```bash
GET /api/admin/patients
```

3. **获取候诊室列表**
```bash
GET /api/admin/waiting-rooms
```

4. **创建挂号**
```bash
POST /api/admin/registrations
{
  "patient_id": 1,
  "schedule_id": 1,
  "waiting_room_id": 1
}
```

### 完整的候诊与分诊流程

1. **获取候诊队列**
```bash
GET /api/admin/waiting/queue/1
```

2. **呼叫第一位患者**
```bash
POST /api/admin/waiting/call
{
  "reg_id": 1,
  "room_id": 2
}
```

3. **确认患者进入诊室**
```bash
POST /api/admin/waiting/confirm-enter
{
  "reg_id": 1
}
```

4. **查看统计信息**
```bash
GET /api/admin/waiting/stats/1
```

---

## 📝 注意事项

1. **并发控制**: 挂号和号源扣减使用了数据库事务和行锁，防止超卖
2. **数据完整性**: 所有外键关系都有完整性约束
3. **状态流转**: 挂号状态流转：待诊 → 就诊中 → 已完成
4. **排队号码**: 每个候诊室每天从 A001 开始编号
5. **时间计算**: 等待时长自动计算（当前时间 - 挂号时间）

---

**开发者**: 洪澍雨 (Hong Shuyu)  
**开发日期**: 2026-01-20

