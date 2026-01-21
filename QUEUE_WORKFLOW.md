# 医院排队叫号系统 - 完整流程说明

## 📋 系统概述

本系统实现了医院的三级排队叫号机制：
1. **患者挂号** → 进入候诊室等待
2. **管理员呼叫** → 患者进入诊室候诊区
3. **医生呼叫** → 患者进入诊室接诊
4. **医生接诊** → 完成就诊

---

## 🔄 完整业务流程

### 阶段一：患者挂号

**操作者：** 患者

**操作步骤：**
1. 患者登录系统
2. 选择科室进行挂号
3. 系统分配排队号码（如 A001）

**数据库变化：**
```sql
-- registration 表
INSERT INTO registration (
    patient_id, 
    schedule_id, 
    waiting_room_id, 
    queue_number, 
    status
) VALUES (
    患者ID, 
    排班ID, 
    候诊室ID, 
    'A001', 
    '待诊'  -- 初始状态
);

-- schedule 表（号源减1）
UPDATE schedule 
SET left_quota = left_quota - 1 
WHERE schedule_id = 排班ID;
```

**前端显示：**
- 患者端：显示"您的号码 A001"，状态为"待诊"
- 医生端：**不显示**该患者（因为还未进入诊室候诊区）
- 管理员端：在候诊队列中显示该患者，状态为"待诊"

---

### 阶段二：管理员呼叫（分诊）

**操作者：** 管理员/分诊护士

**操作步骤：**
1. 管理员在"候诊与分诊管理"页面查看候诊队列
2. 点击"呼叫"按钮，呼叫患者进入诊室
3. 患者听到广播后前往指定诊室

**API调用：**
```javascript
POST /api/admin/waiting/call
{
    "reg_id": 挂号ID,
    "room_id": 诊室ID
}
```

**数据库变化：**
```sql
-- registration 表（状态变更）
UPDATE registration 
SET status = '就诊中' 
WHERE reg_id = 挂号ID;

-- triage_record 表（创建或更新分诊记录）
INSERT INTO triage_record (
    patient_id, 
    waiting_room_id, 
    room_id, 
    call_status, 
    triage_time
) VALUES (
    患者ID, 
    候诊室ID, 
    诊室ID, 
    '已进入',  -- 表示已进入诊室候诊区
    NOW()
);
```

**前端显示：**
- 患者端：状态更新为"就诊中"
- 医生端：**开始显示**该患者，状态为"已进入"（绿色标签）
- 管理员端：状态更新为"就诊中"

**关键点：**
- 只有在这一步之后，医生端才能看到该患者
- `registration.status = '就诊中'` 是医生端查询的过滤条件
- `triage_record.call_status = '已进入'` 表示患者已在诊室候诊区等待

---

### 阶段三：医生呼叫

**操作者：** 医生

**操作步骤：**
1. 医生在工作站看到候诊患者列表（状态为"已进入"或"正在呼叫"）
2. 点击"呼叫"按钮，呼叫患者进入诊室
3. 患者听到诊室内的叫号后进入

**API调用：**
```javascript
POST /api/doctor/patients/call
{
    "regId": 挂号ID
}
```

**数据库变化：**
```sql
-- triage_record 表（更新呼叫状态）
UPDATE triage_record 
SET call_status = '正在呼叫', 
    triage_time = NOW() 
WHERE patient_id = 患者ID 
  AND waiting_room_id = 候诊室ID
ORDER BY triage_time DESC 
LIMIT 1;

-- registration 表（状态保持不变）
-- status 仍然是 '就诊中'
```

**前端显示：**
- 患者端：可能显示"正在呼叫您"的提示
- 医生端：该患者状态变为"正在呼叫"（橙色标签）
- 管理员端：可以看到呼叫状态更新

**关键点：**
- `registration.status` 保持为 `'就诊中'`，不变
- 只更新 `triage_record.call_status` 为 `'正在呼叫'`
- 医生端通过 `call_status` 区分患者是"已进入"还是"正在呼叫"
- **允许重复呼叫**：即使患者已经是"正在呼叫"状态，医生也可以再次呼叫

---

### 阶段四：医生接诊（完成就诊）

**操作者：** 医生

**操作步骤：**
1. 医生为患者诊断
2. 录入病历信息（主诉、现病史、诊断、处方等）
3. 点击"提交"完成就诊

**API调用：**
```javascript
POST /api/doctor/diagnose/submit
{
    "regId": 挂号ID,
    "patientId": 患者ID,
    "chiefComplaint": "主诉",
    "presentIllness": "现病史",
    "diagnosis": "诊断",
    "prescription": "处方"
}
```

**数据库变化：**
```sql
-- medical_record 表（创建病历记录）
INSERT INTO medical_record (
    patient_id, 
    doctor_id, 
    chief_complaint, 
    present_illness, 
    diagnosis, 
    prescription, 
    create_time
) VALUES (
    患者ID, 
    医生ID, 
    '主诉', 
    '现病史', 
    '诊断', 
    '处方', 
    NOW()
);

-- registration 表（状态变更为已完成）
UPDATE registration 
SET status = '已完成' 
WHERE reg_id = 挂号ID;

-- triage_record 表（删除本次候诊记录）
DELETE FROM triage_record 
WHERE patient_id = 患者ID 
  AND waiting_room_id = 候诊室ID
ORDER BY triage_time DESC 
LIMIT 1;
```

**前端显示：**
- 患者端：候诊状态消失，可以在"我的病历"中查看就诊记录
- 医生端：该患者从候诊队列中消失
- 管理员端：状态更新为"已完成"

**关键点：**
- 接诊完成后会删除 `triage_record` 记录
- `triage_record` 表只保存当前正在候诊的患者
- 历史候诊记录可以通过 `registration` 表查询

---

## 📊 状态流转图

```
患者挂号
   ↓
[待诊] ← registration.status
   ↓ (管理员呼叫)
[就诊中] + [已进入] ← registration.status + triage_record.call_status
   ↓ (医生呼叫)
[就诊中] + [正在呼叫] ← registration.status + triage_record.call_status
   ↓ (医生接诊完成)
[已完成] ← registration.status
```

---

## 🔍 数据库状态说明

### registration.status（挂号状态）

| 状态值 | 说明 | 何时设置 |
|--------|------|----------|
| `待诊` | 患者已挂号，在候诊室等待 | 患者挂号时 |
| `复诊` | 患者过号后重新排队 | 管理员点击"过号"时 |
| `就诊中` | 患者已进入诊室候诊区或正在就诊 | 管理员呼叫时 |
| `已完成` | 就诊完成 | 医生提交病历时 |
| `已退号` | 患者取消挂号 | 管理员或患者退号时 |
| `已过期` | 挂号过期未就诊 | 系统定时任务 |

### triage_record.call_status（呼叫状态）

| 状态值 | 说明 | 何时设置 |
|--------|------|----------|
| `已进入` | 患者已进入诊室候诊区，等待医生呼叫 | 管理员呼叫时 |
| `正在呼叫` | 医生正在呼叫患者进入诊室 | 医生呼叫时 |
| `过号` | 患者未响应呼叫，过号 | 管理员点击"过号"时 |

---

## 🎯 关键查询逻辑

### 医生端：获取候诊队列

```sql
SELECT r.*, p.*, t.call_status
FROM registration r
JOIN schedule s ON r.schedule_id = s.schedule_id
JOIN patient p ON r.patient_id = p.patient_id
LEFT JOIN triage_record t ON r.patient_id = t.patient_id 
    AND r.waiting_room_id = t.waiting_room_id
WHERE s.doctor_id = 当前医生ID
  AND r.status = '就诊中'  -- 关键过滤条件
ORDER BY r.queue_number ASC;
```

**说明：**
- 只查询 `status = '就诊中'` 的患者
- 通过 `call_status` 区分患者是"已进入"还是"正在呼叫"

### 管理员端：获取候诊队列

```sql
SELECT r.*, p.*, d.name AS doctor_name
FROM registration r
JOIN patient p ON r.patient_id = p.patient_id
JOIN schedule s ON r.schedule_id = s.schedule_id
JOIN doctor d ON s.doctor_id = d.doctor_id
WHERE r.waiting_room_id = 候诊室ID
  AND r.status IN ('待诊', '就诊中')  -- 显示待诊和就诊中的患者
ORDER BY r.queue_number ASC;
```

### 患者端：获取我的挂号状态

```sql
SELECT r.*, d.name AS doctor_name, dept.dept_name
FROM registration r
JOIN schedule s ON r.schedule_id = s.schedule_id
JOIN doctor d ON s.doctor_id = d.doctor_id
JOIN department dept ON s.dept_id = dept.dept_id
WHERE r.patient_id = 当前患者ID
  AND r.status IN ('待诊', '就诊中')  -- 只显示活跃的挂号
ORDER BY r.reg_time DESC
LIMIT 1;
```

---

## ⚠️ 注意事项

### 1. 并发控制

在呼叫患者时，使用行锁防止并发问题：

```python
reg = Registration.query.filter_by(reg_id=reg_id).with_for_update().first()
```

### 2. 状态校验

每个操作都需要校验当前状态是否允许：

- **管理员呼叫**：只能呼叫 `status = '待诊'` 的患者
- **医生呼叫**：只能呼叫 `status = '就诊中'` 的患者（不限制 `call_status`，允许重复呼叫）
- **医生接诊**：只能接诊 `status = '就诊中'` 的患者

### 3. 数据一致性

- 创建 `triage_record` 时，必须同时更新 `registration.status`
- 完成就诊时，必须同时创建 `medical_record` 和更新 `registration.status`

### 4. 前端状态映射

前端使用的状态名称与数据库不同，需要映射：

| 数据库状态 | 前端显示 | 颜色 |
|-----------|---------|------|
| `call_status = '已进入'` | "已进入" | 绿色 |
| `call_status = '正在呼叫'` | "正在呼叫" | 橙色 |
| `call_status = '过号'` | "过号" | 灰色 |
| `status = '待诊'` | "待诊" | 蓝色 |
| `status = '已完成'` | "已完成" | 绿色 |

---

## 🧪 测试场景

### 场景1：正常流程

1. 患者挂号 → 状态：`待诊`
2. 管理员呼叫 → 状态：`就诊中` + `已进入`
3. 医生呼叫 → 状态：`就诊中` + `正在呼叫`
4. 医生接诊 → 状态：`已完成`

### 场景2：患者过号

1. 患者挂号 → 状态：`待诊`
2. 管理员呼叫 → 状态：`就诊中` + `已进入`
3. 管理员点击"过号" → 状态：`复诊` + `过号`

### 场景3：患者退号

1. 患者挂号 → 状态：`待诊`
2. 管理员点击"退号" → 状态：`已退号`，号源恢复

---

## 📝 API接口总结

### 患者端

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/patient/register-appointment` | POST | 患者挂号 |
| `/api/patient/my-registrations/:id` | GET | 查看我的挂号 |

### 管理员端

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/admin/waiting/queue/:id` | GET | 获取候诊队列 |
| `/api/admin/waiting/call` | POST | 呼叫患者（分诊） |
| `/api/admin/waiting/skip` | POST | 过号处理 |

### 医生端

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/doctor/patients` | GET | 获取候诊队列 |
| `/api/doctor/patients/call` | POST | 呼叫患者 |
| `/api/doctor/diagnose/submit` | POST | 提交病历（完成就诊） |

---

## 🎉 总结

本系统实现了完整的三级排队叫号机制：

1. **患者挂号** → 进入候诊室（`待诊`）
2. **管理员呼叫** → 进入诊室候诊区（`就诊中` + `已进入`）
3. **医生呼叫** → 进入诊室（`就诊中` + `正在呼叫`）
4. **医生接诊** → 完成就诊（`已完成`）

通过 `registration.status` 和 `triage_record.call_status` 两个字段的组合，实现了精确的状态控制和权限隔离。

