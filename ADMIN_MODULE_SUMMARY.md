# 管理员模块完整总结

## 目录
1. [架构概览](#架构概览)
2. [代码文件清单](#代码文件清单)
3. [数据流程详解](#数据流程详解)
4. [核心功能实现](#核心功能实现)
5. [数据库操作流程](#数据库操作流程)

---

## 架构概览

管理员模块采用 **前后端分离** 架构，遵循 **MVC模式**：

```
┌─────────────────────────────────────────────────────────────┐
│                        前端 (Vue 3)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  View 层     │  │  API 层      │  │  Router 层   │      │
│  │  (*.vue)     │→ │  (admin.js)  │→ │  (axios)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            ↓ HTTP Request
┌─────────────────────────────────────────────────────────────┐
│                      后端 (Flask)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Blueprint 层 │→ │  Model 层    │→ │  Database    │      │
│  │  (admin.py)  │  │  (admin.py)  │  │  (MySQL)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

---

## 代码文件清单

### 前端文件 (Vue 3 + Element Plus)

#### 1. 页面组件 (Views)
```
client/src/views/Admin/
├── AdminLayout.vue      # 管理员主布局（侧边栏+顶栏）
├── Dashboard.vue        # 数据总览页面
├── Registration.vue     # 挂号管理页面
├── Waiting.vue          # 候诊与分诊管理页面
├── Schedule.vue         # 排班管理页面
└── Triage.vue          # 分诊管理页面（备用）
```

#### 2. API接口层
```
client/src/api/
├── request.js          # Axios封装（请求/响应拦截器）
└── admin.js            # 管理员所有API接口（25个接口）
```

#### 3. 路由配置
```
client/src/router/index.js  # 管理员路由配置
```

### 后端文件 (Flask + SQLAlchemy)

#### 1. Blueprint层（控制器）
```
server/app/blueprints/
└── admin.py            # 管理员所有API端点（25个接口）
```

#### 2. Model层（数据模型）
```
server/app/models/
└── admin.py            # 管理员相关数据模型（11个模型）
```

#### 3. 数据库脚本
```
database/
├── 00_base.sql         # 基础表（admin, sys_role）
├── 01_patient.sql      # 患者相关表
├── 02_doctor.sql       # 医生相关表
└── 03_admin.sql        # 管理员测试数据
```

---

## 数据流程详解

### 完整的数据流转过程

以 **"管理员呼叫患者"** 为例，展示从前端点击按钮到数据库更新的完整流程：

```
┌─────────────────────────────────────────────────────────────┐
│ 第1步：用户操作 (前端页面)                                   │
└─────────────────────────────────────────────────────────────┘
  用户在 Waiting.vue 页面点击"呼叫"按钮
  ↓
  触发 handleCall(row) 函数
  ↓
  准备数据: { reg_id: 123 }

┌─────────────────────────────────────────────────────────────┐
│ 第2步：API调用 (前端API层)                                   │
└─────────────────────────────────────────────────────────────┘
  调用 admin.js 中的 callPatient(data) 函数
  ↓
  使用 request 实例发送 HTTP POST 请求
  ↓
  URL: http://localhost:5000/api/admin/waiting/call
  Method: POST
  Body: { "reg_id": 123 }

┌─────────────────────────────────────────────────────────────┐
│ 第3步：请求拦截 (Axios拦截器)                                │
└─────────────────────────────────────────────────────────────┘
  request.js 的请求拦截器处理
  ↓
  添加请求头、超时设置等
  ↓
  发送到后端服务器

┌─────────────────────────────────────────────────────────────┐
│ 第4步：路由匹配 (Flask Blueprint)                            │
└─────────────────────────────────────────────────────────────┘
  Flask接收请求: POST /api/admin/waiting/call
  ↓
  匹配到 admin_bp 蓝图的 call_patient() 函数
  ↓
  @admin_bp.route('/waiting/call', methods=['POST'])

┌─────────────────────────────────────────────────────────────┐
│ 第5步：业务逻辑处理 (Blueprint层)                            │
└─────────────────────────────────────────────────────────────┘
  1. 解析请求数据: data = request.json
  2. 获取参数: reg_id = data.get('reg_id')
  3. 查询数据库: reg = Registration.query.get(reg_id)
  4. 验证状态: if reg.status not in ['待诊']
  5. 更新数据: reg.status = '就诊中'
  6. 创建分诊记录: triage = TriageRecord(...)
  7. 提交事务: db.session.commit()

┌─────────────────────────────────────────────────────────────┐
│ 第6步：数据库操作 (SQLAlchemy ORM)                           │
└─────────────────────────────────────────────────────────────┘
  SQLAlchemy将Python对象转换为SQL语句
  ↓
  生成SQL: 
    UPDATE registration 
    SET status = '就诊中' 
    WHERE reg_id = 123;
  ↓
  INSERT INTO triage_record (...) VALUES (...);
  ↓
  执行SQL并提交到MySQL数据库

┌─────────────────────────────────────────────────────────────┐
│ 第7步：响应返回 (Flask → 前端)                               │
└─────────────────────────────────────────────────────────────┘
  后端返回JSON响应:
  {
    "message": "Patient called successfully",
    "triage_id": 456
  }
  ↓
  HTTP Status: 200 OK

┌─────────────────────────────────────────────────────────────┐
│ 第8步：响应拦截 (Axios拦截器)                                │
└─────────────────────────────────────────────────────────────┘
  request.js 的响应拦截器处理
  ↓
  提取 response.data
  ↓
  返回给调用方

┌─────────────────────────────────────────────────────────────┐
│ 第9步：UI更新 (前端页面)                                     │
└─────────────────────────────────────────────────────────────┘
  handleCall() 函数接收响应
  ↓
  显示成功消息: ElMessage.success('正在呼叫...')
  ↓
  刷新队列数据: fetchWaitingQueue()
  ↓
  页面重新渲染，显示最新数据
```

---

## 核心功能实现

### 功能1：数据总览 (Dashboard)

#### 前端实现
**文件**: `client/src/views/Admin/Dashboard.vue`

```vue
<script setup>
import { ref, onMounted } from 'vue'
import { getDashboardStats, getWaitingRoomsStatus } from '@/api/admin'

const stats = ref({
  todayRegistrations: 0,
  waitingPatients: 0,
  completedToday: 0,
  onDutyDoctors: 0
})

// 获取统计数据
const fetchStats = async () => {
  try {
    const data = await getDashboardStats()
    stats.value = data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

onMounted(() => {
  fetchStats()
})
</script>
```

#### API层
**文件**: `client/src/api/admin.js`

```javascript
export function getDashboardStats() {
  return request({
    url: '/admin/dashboard/stats',
    method: 'get'
  })
}
```

#### 后端实现
**文件**: `server/app/blueprints/admin.py`

```python
@admin_bp.route('/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """获取仪表盘统计数据"""
    try:
        today = date.today()
        
        # 今日挂号数
        today_registrations = Registration.query.filter(
            func.date(Registration.reg_time) == today
        ).count()
        
        # 候诊人数
        waiting_patients = Registration.query.filter(
            Registration.status.in_(['待诊', '就诊中'])
        ).count()
        
        # 返回JSON
        return jsonify({
            'todayRegistrations': today_registrations,
            'waitingPatients': waiting_patients,
            # ...
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

**数据库查询**:
```sql
-- 今日挂号数
SELECT COUNT(*) FROM registration 
WHERE DATE(reg_time) = CURDATE();

-- 候诊人数
SELECT COUNT(*) FROM registration 
WHERE status IN ('待诊', '就诊中');
```

---

### 功能2：挂号管理 (Registration)

#### 前端实现
**文件**: `client/src/views/Admin/Registration.vue`

```vue
<script setup>
// 新增挂号
const handleCreate = async () => {
  try {
    await createRegistration({
      patient_id: form.patient_id,
      schedule_id: form.schedule_id,
      waiting_room_id: form.waiting_room_id
    })
    
    ElMessage.success('挂号成功')
    fetchRegistrations()  // 刷新列表
  } catch (error) {
    console.error('挂号失败:', error)
  }
}
</script>
```

#### 后端实现
```python
@admin_bp.route('/registrations', methods=['POST'])
def create_registration():
    """新增挂号"""
    try:
        data = request.json
        
        # 1. 检查排班号源
        schedule = Schedule.query.filter_by(
            schedule_id=schedule_id
        ).with_for_update().first()
        
        if schedule.left_quota <= 0:
            return jsonify({'error': 'No quota left'}), 409
        
        # 2. 生成排队号码
        queue_number = generate_queue_number(waiting_room_id, today_str)
        
        # 3. 创建挂号记录
        new_reg = Registration(
            patient_id=patient_id,
            schedule_id=schedule_id,
            waiting_room_id=waiting_room_id,
            queue_number=queue_number,
            status='待诊'
        )
        
        # 4. 扣减号源
        schedule.left_quota -= 1
        
        # 5. 提交到数据库
        db.session.add(new_reg)
        db.session.commit()
        
        return jsonify({'message': 'Success', 'reg_id': new_reg.reg_id}), 201
        
    except Exception as e:
        db.session.rollback()  # 回滚事务
        return jsonify({'error': str(e)}), 500
```

**数据库操作**:
```sql
-- 1. 查询排班（加锁）
SELECT * FROM schedule 
WHERE schedule_id = 123 
FOR UPDATE;

-- 2. 插入挂号记录
INSERT INTO registration (
    patient_id, schedule_id, waiting_room_id, 
    queue_number, status, reg_time
) VALUES (
    456, 123, 1, 'A001', '待诊', NOW()
);

-- 3. 更新号源
UPDATE schedule 
SET left_quota = left_quota - 1 
WHERE schedule_id = 123;

-- 4. 提交事务
COMMIT;
```

---

### 功能3：候诊管理 (Waiting)

#### 前端实现
**文件**: `client/src/views/Admin/Waiting.vue`

```vue
<template>
  <!-- 候诊队列表格 -->
  <el-table :data="waitingQueue">
    <el-table-column prop="queue_number" label="排队号" />
    <el-table-column prop="patient_name" label="患者姓名" />
    <el-table-column label="操作">
      <template #default="scope">
        <el-button @click="handleCall(scope.row)">呼叫</el-button>
        <el-button @click="handleSkip(scope.row)">过号</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
// 呼叫患者
const handleCall = async (row) => {
  try {
    await callPatient({ reg_id: row.reg_id })
    ElMessage.success(`正在呼叫 ${row.patient_name}`)
    fetchWaitingQueue()  // 刷新队列
  } catch (error) {
    console.error('呼叫失败:', error)
  }
}
</script>
```

#### 后端实现
```python
@admin_bp.route('/waiting/call', methods=['POST'])
def call_patient():
    """呼叫患者"""
    try:
        reg_id = request.json.get('reg_id')
        
        # 1. 获取挂号记录
        reg = Registration.query.get(reg_id)
        
        # 2. 更新状态
        reg.status = '就诊中'
        
        # 3. 创建分诊记录
        triage = TriageRecord(
            patient_id=reg.patient_id,
            waiting_room_id=reg.waiting_room_id,
            room_id=room_id,
            call_status='已进入'
        )
        db.session.add(triage)
        
        # 4. 提交
        db.session.commit()
        
        return jsonify({'message': 'Success'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
```

**数据库操作**:
```sql
-- 1. 更新挂号状态
UPDATE registration 
SET status = '就诊中' 
WHERE reg_id = 123;

-- 2. 插入分诊记录
INSERT INTO triage_record (
    patient_id, waiting_room_id, room_id, 
    call_status, triage_time
) VALUES (
    456, 1, 2, '已进入', NOW()
);

COMMIT;
```

---

## 数据库操作流程

### SQLAlchemy ORM 工作原理

#### 1. 查询操作 (SELECT)

**Python代码**:
```python
# 查询单条记录
patient = Patient.query.get(patient_id)

# 条件查询
registrations = Registration.query.filter_by(status='待诊').all()

# 复杂查询
results = db.session.query(
    Registration, Patient.name
).join(
    Patient, Registration.patient_id == Patient.patient_id
).filter(
    Registration.status == '待诊'
).all()
```

**生成的SQL**:
```sql
-- query.get()
SELECT * FROM patient WHERE patient_id = 123;

-- filter_by()
SELECT * FROM registration WHERE status = '待诊';

-- join查询
SELECT registration.*, patient.name 
FROM registration 
JOIN patient ON registration.patient_id = patient.patient_id 
WHERE registration.status = '待诊';
```

#### 2. 插入操作 (INSERT)

**Python代码**:
```python
# 创建对象
new_reg = Registration(
    patient_id=456,
    schedule_id=123,
    status='待诊'
)

# 添加到会话
db.session.add(new_reg)

# 提交事务
db.session.commit()

# 获取自动生成的ID
print(new_reg.reg_id)
```

**生成的SQL**:
```sql
INSERT INTO registration (
    patient_id, schedule_id, status, reg_time
) VALUES (
    456, 123, '待诊', NOW()
);

-- 返回自动生成的ID
SELECT LAST_INSERT_ID();
```

#### 3. 更新操作 (UPDATE)

**Python代码**:
```python
# 查询记录
reg = Registration.query.get(123)

# 修改属性
reg.status = '已完成'

# 提交事务
db.session.commit()
```

**生成的SQL**:
```sql
UPDATE registration 
SET status = '已完成' 
WHERE reg_id = 123;
```

#### 4. 删除操作 (DELETE)

**Python代码**:
```python
# 查询记录
schedule = Schedule.query.get(789)

# 删除
db.session.delete(schedule)

# 提交事务
db.session.commit()
```

**生成的SQL**:
```sql
DELETE FROM schedule 
WHERE schedule_id = 789;
```

#### 5. 事务管理

**Python代码**:
```python
try:
    # 开始事务（自动）
    reg = Registration(...)
    db.session.add(reg)
    
    schedule.left_quota -= 1
    
    # 提交事务
    db.session.commit()
    
except Exception as e:
    # 回滚事务
    db.session.rollback()
    raise e
```

**SQL事务**:
```sql
START TRANSACTION;

INSERT INTO registration (...) VALUES (...);
UPDATE schedule SET left_quota = left_quota - 1 WHERE ...;

COMMIT;  -- 成功时提交

-- 或
ROLLBACK;  -- 失败时回滚
```

---

## 关键技术点

### 1. 请求拦截器 (request.js)

```javascript
// 请求拦截器：在发送请求前处理
request.interceptors.request.use(
  config => {
    // 可以添加token认证
    // config.headers['Authorization'] = 'Bearer ' + token
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器：在接收响应后处理
request.interceptors.response.use(
  response => {
    return response.data  // 直接返回数据部分
  },
  error => {
    // 统一错误处理
    ElMessage.error(error.response?.data?.error || '请求失败')
    return Promise.reject(error)
  }
)
```

### 2. 数据库连接池 (Flask-SQLAlchemy)

```python
# server/config.py
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:password@localhost:3306/hospital'
SQLALCHEMY_POOL_SIZE = 10  # 连接池大小
SQLALCHEMY_MAX_OVERFLOW = 20  # 最大溢出连接数
```

### 3. 并发控制 (悲观锁)

```python
# 使用 with_for_update() 加行锁
schedule = Schedule.query.filter_by(
    schedule_id=schedule_id
).with_for_update().first()

# 生成SQL: SELECT ... FOR UPDATE
```

### 4. 错误处理

```python
try:
    # 数据库操作
    db.session.commit()
except Exception as e:
    # 回滚事务
    db.session.rollback()
    # 返回错误
    return jsonify({'error': str(e)}), 500
```

---

## 总结

管理员模块的数据流转遵循标准的 **MVC架构**：

1. **View层** (Vue组件)：用户交互界面
2. **Controller层** (Flask Blueprint)：业务逻辑处理
3. **Model层** (SQLAlchemy ORM)：数据模型定义
4. **Database层** (MySQL)：数据持久化存储

**关键流程**：
```
用户操作 → Vue组件 → API调用 → Axios请求 → Flask路由 
→ Blueprint处理 → ORM操作 → SQL执行 → 数据库更新 
→ 响应返回 → 前端更新
```

这种架构的优点：
- ✅ 前后端分离，职责清晰
- ✅ ORM简化数据库操作
- ✅ 统一的错误处理
- ✅ 易于维护和扩展
