# Admin 模块完整实现文档

## 📋 概述

本文档说明了医院挂号与病历管理系统中**管理员模块**的完整后端实现。

**开发者**: 洪澍雨 (Hong Shuyu)  
**开发日期**: 2026-01-20  
**模块功能**: 数据总览、挂号管理、候诊与分诊管理、排班管理

---

## 📁 文件结构

```
Hospital_System-dev/
├── server/
│   ├── app/
│   │   ├── blueprints/
│   │   │   ├── admin.py              # ✅ Admin蓝图（所有API接口）
│   │   │   ├── ADMIN_API.md          # ✅ API文档
│   │   │   ├── doctor.py             # 已完成（参考）
│   │   │   └── patient.py            # 待完成
│   │   ├── models/
│   │   │   ├── admin.py              # ✅ Admin模型（导入其他模型）
│   │   │   ├── base.py               # 基础配置
│   │   │   ├── doctor.py             # 医生相关模型
│   │   │   └── patient.py            # 患者相关模型
│   │   └── __init__.py               # ✅ 已注册admin_bp
│   ├── test_admin_api.py             # ✅ API测试脚本
│   └── run.py
├── client/
│   └── src/
│       └── views/
│           └── Admin/
│               ├── Dashboard.vue      # 前端页面（已完成）
│               ├── Registration.vue   # 前端页面（已完成）
│               ├── Waiting.vue        # 前端页面（已完成）
│               ├── Schedule.vue       # 前端页面（已完成）
│               ├── AdminLayout.vue    # 前端布局（已完成）
│               ├── API_INTEGRATION.md # ✅ 前端集成指南
│               └── README.md          # 前端说明文档
└── database/
    └── 03_admin.sql                   # 数据库表结构
```

---

## 🎯 功能模块

### 1. Dashboard API - 数据总览

**功能**:
- 获取今日挂号数、候诊人数、已完成数、在岗医生数
- 获取所有候诊室的实时状态（当前人数、容量、占用率）
- 获取今日所有排班信息及号源使用情况

**API接口**:
- `GET /api/admin/dashboard/stats` - 统计数据
- `GET /api/admin/dashboard/waiting-rooms` - 候诊室状态
- `GET /api/admin/dashboard/today-schedules` - 今日排班

---

### 2. Registration API - 挂号管理

**功能**:
- 查询挂号记录（支持按患者姓名、状态、日期搜索）
- 新增挂号（自动生成排队号、扣减号源）
- 修改挂号信息（更换排班、候诊室）
- 退号处理（恢复号源）

**API接口**:
- `GET /api/admin/registrations` - 获取挂号列表
- `POST /api/admin/registrations` - 新增挂号
- `PUT /api/admin/registrations/<reg_id>` - 修改挂号
- `POST /api/admin/registrations/<reg_id>/cancel` - 退号

**核心特性**:
- ✅ 并发控制：使用数据库事务和行锁防止超卖
- ✅ 自动生成排队号：每个候诊室每天从 A001 开始
- ✅ 号源管理：自动扣减和恢复排班的剩余号源

---

### 3. Waiting & Triage API - 候诊与分诊管理

**功能**:
- 查看指定候诊室的候诊队列（按排队号排序）
- 呼叫患者（创建分诊记录）
- 过号处理（标记未到患者）
- 确认患者进入诊室
- 统计信息（候诊人数、平均等待时间、完成数、过号数）

**API接口**:
- `GET /api/admin/waiting/queue/<waiting_room_id>` - 获取候诊队列
- `POST /api/admin/waiting/call` - 呼叫患者
- `POST /api/admin/waiting/skip` - 过号处理
- `POST /api/admin/waiting/confirm-enter` - 确认进入诊室
- `GET /api/admin/waiting/stats/<waiting_room_id>` - 统计信息

**核心特性**:
- ✅ 实时计算等待时长（当前时间 - 挂号时间）
- ✅ 状态流转：待诊 → 就诊中 → 已完成
- ✅ 分诊记录管理：正在呼叫、过号、已进入

---

### 4. Schedule API - 排班管理

**功能**:
- 查询排班记录（支持按日期、科室搜索）
- 新增排班（检查重复排班）
- 修改排班信息（自动调整剩余号源）
- 切换排班状态（正常/停诊）
- 删除排班（检查是否有挂号记录）

**API接口**:
- `GET /api/admin/schedules` - 获取排班列表
- `POST /api/admin/schedules` - 新增排班
- `PUT /api/admin/schedules/<schedule_id>` - 修改排班
- `POST /api/admin/schedules/<schedule_id>/toggle-status` - 切换状态
- `DELETE /api/admin/schedules/<schedule_id>` - 删除排班

**核心特性**:
- ✅ 唯一性约束：同一医生、同一天、同一时段只能有一个排班
- ✅ 号源管理：修改总号源时自动调整剩余号源
- ✅ 安全删除：只能删除没有挂号记录的排班

---

### 5. 辅助数据API

**功能**: 为前端下拉选择提供数据

**API接口**:
- `GET /api/admin/patients` - 获取患者列表
- `GET /api/admin/schedules/available` - 获取可用排班列表
- `GET /api/admin/waiting-rooms` - 获取候诊室列表
- `GET /api/admin/departments` - 获取科室列表
- `GET /api/admin/doctors` - 获取医生列表（支持按科室筛选）
- `GET /api/admin/consultation-rooms` - 获取诊室列表

---

## 🗄️ 数据库设计

### 核心表关系

```
Patient (患者)
    ↓
Registration (挂号单) ← Schedule (排班) ← Doctor (医生)
    ↓                                        ↑
WaitingRoom (候诊室)                    Department (科室)
    ↓
TriageRecord (分诊记录) → ConsultationRoom (诊室)
```

### 主要表结构

1. **registration (挂号单表)**
   - `reg_id`: 主键
   - `patient_id`: 外键 → patient
   - `schedule_id`: 外键 → schedule
   - `waiting_room_id`: 外键 → waiting_room
   - `queue_number`: 排队号（如 A001）
   - `status`: 状态（待诊/就诊中/已完成/已退号/已过期）

2. **schedule (排班表)**
   - `schedule_id`: 主键
   - `doctor_id`: 外键 → doctor
   - `dept_id`: 外键 → department
   - `room_id`: 外键 → consultation_room
   - `work_date`: 出诊日期
   - `shift_type`: 时段（上午/下午/晚间）
   - `total_quota`: 总号源
   - `left_quota`: 剩余号源

3. **triage_record (分诊记录表)**
   - `triage_id`: 主键
   - `patient_id`: 外键 → patient
   - `waiting_room_id`: 外键 → waiting_room
   - `room_id`: 外键 → consultation_room
   - `call_status`: 呼叫状态（正在呼叫/过号/已进入）

---

## 🔒 安全性与完整性

### 1. 并发控制

**问题**: 多个管理员同时为患者挂号，可能导致号源超卖

**解决方案**:
```python
# 使用行锁防止并发问题
schedule = Schedule.query.filter_by(schedule_id=schedule_id).with_for_update().first()

if schedule.left_quota <= 0:
    return jsonify({'error': 'No quota left'}), 409

schedule.left_quota -= 1
db.session.commit()
```

### 2. 数据完整性

- ✅ 主键约束：所有表都有主键
- ✅ 外键约束：确保引用完整性
- ✅ 唯一性约束：防止重复排班
- ✅ 枚举约束：状态字段使用枚举类型

### 3. 业务规则验证

- ✅ 只能修改"待诊"状态的挂号
- ✅ 只能退"待诊"状态的挂号
- ✅ 只能删除没有挂号记录的排班
- ✅ 排班必须有剩余号源才能挂号

---

## 🚀 使用指南

### 1. 启动后端服务

```bash
cd server
python run.py
```

服务将在 `http://localhost:5000` 启动

### 2. 测试API接口

```bash
cd server
python test_admin_api.py
```

### 3. 前端集成

参考 `client/src/views/Admin/API_INTEGRATION.md` 文档

---

## 📊 API调用示例

### 示例1: 完整的挂号流程

```python
import requests

BASE_URL = "http://localhost:5000/api/admin"

# 1. 获取可用排班
response = requests.get(f"{BASE_URL}/schedules/available")
schedules = response.json()

# 2. 获取患者列表
response = requests.get(f"{BASE_URL}/patients")
patients = response.json()

# 3. 获取候诊室列表
response = requests.get(f"{BASE_URL}/waiting-rooms")
waiting_rooms = response.json()

# 4. 创建挂号
data = {
    "patient_id": patients[0]['patient_id'],
    "schedule_id": schedules[0]['schedule_id'],
    "waiting_room_id": waiting_rooms[0]['waiting_room_id']
}
response = requests.post(f"{BASE_URL}/registrations", json=data)
result = response.json()
print(f"挂号成功，排队号: {result['queue_number']}")
```

### 示例2: 候诊与分诊流程

```python
# 1. 获取候诊队列
waiting_room_id = 1
response = requests.get(f"{BASE_URL}/waiting/queue/{waiting_room_id}")
queue = response.json()

# 2. 呼叫第一位患者
if queue:
    first_patient = queue[0]
    data = {"reg_id": first_patient['reg_id']}
    response = requests.post(f"{BASE_URL}/waiting/call", json=data)
    print("呼叫成功")
    
    # 3. 确认患者进入诊室
    response = requests.post(f"{BASE_URL}/waiting/confirm-enter", json=data)
    print("患者已进入诊室")
```

---

## 🧪 测试数据

### 前置条件

确保数据库中有以下测试数据：

1. **患者数据** (patient表)
2. **科室数据** (department表)
3. **医生数据** (doctor表)
4. **诊室数据** (consultation_room表)
5. **候诊室数据** (waiting_room表)

可以运行以下SQL初始化测试数据：

```sql
-- 参考 database/01_patient.sql
-- 参考 database/02_doctor.sql
-- 参考 database/03_admin.sql
```

---

## 📝 代码规范

### 1. 命名规范

- **函数名**: 使用下划线命名法 (snake_case)
  - 例: `get_registrations()`, `create_schedule()`

- **变量名**: 使用下划线命名法
  - 例: `waiting_room_id`, `schedule_list`

- **API路由**: 使用小写和连字符
  - 例: `/api/admin/waiting-rooms`, `/api/admin/schedules`

### 2. 响应格式

**成功响应**:
```json
{
  "message": "操作成功",
  "data": {...}
}
```

**错误响应**:
```json
{
  "error": "错误描述"
}
```

**列表响应**:
```json
{
  "list": [...],
  "total": 100,
  "page": 1,
  "pageSize": 10
}
```

### 3. HTTP状态码

- `200`: 成功
- `201`: 创建成功
- `400`: 请求参数错误
- `404`: 资源不存在
- `409`: 冲突（如号源不足）
- `500`: 服务器内部错误

---

## 🐛 常见问题

### 1. 数据库连接失败

**问题**: `sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError)`

**解决方案**: 检查 `server/config.py` 中的数据库配置

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:your_password@localhost:3306/hospital_system'
```

### 2. 外键约束错误

**问题**: `Cannot add or update a child row: a foreign key constraint fails`

**解决方案**: 确保引用的数据存在（如患者、排班、候诊室等）

### 3. 号源不足

**问题**: `No quota left`

**解决方案**: 
- 检查排班的 `left_quota` 是否大于0
- 或者创建新的排班

### 4. 重复排班

**问题**: `Schedule already exists for this doctor at this time`

**解决方案**: 同一医生、同一天、同一时段只能有一个排班

---

## 📚 参考文档

1. **API文档**: `server/app/blueprints/ADMIN_API.md`
2. **前端集成指南**: `client/src/views/Admin/API_INTEGRATION.md`
3. **前端功能说明**: `client/src/views/Admin/README.md`
4. **需求分析**: `需求分析.md`
5. **数据库设计**: `database/03_admin.sql`

---

## ✅ 完成清单

- [x] 完善 `server/app/models/admin.py`
- [x] 实现 `server/app/blueprints/admin.py` - Dashboard API
- [x] 实现 `server/app/blueprints/admin.py` - Registration API
- [x] 实现 `server/app/blueprints/admin.py` - Waiting & Triage API
- [x] 实现 `server/app/blueprints/admin.py` - Schedule API
- [x] 在 `server/app/__init__.py` 中注册 admin_bp
- [x] 创建 API 文档
- [x] 创建前端集成指南
- [x] 创建测试脚本
- [x] 创建完整实现文档

---

## 🎉 总结

Admin模块的后端实现已经完成，包括：

1. **25个API接口**，覆盖所有管理功能
2. **完整的并发控制**，防止号源超卖
3. **详细的API文档**，方便前端集成
4. **测试脚本**，验证接口功能
5. **前端集成指南**，提供完整示例

所有代码都遵循了项目规范，参考了已完成的doctor模块，确保代码风格一致。

---

**开发者**: 洪澍雨 (Hong Shuyu)  
**联系方式**: [GitHub/Email]  
**开发日期**: 2026-01-20  
**版本**: v1.0

