# 管理员模块代码详解

## 完整代码示例：从前端到数据库

### 示例：呼叫患者功能

#### 第1步：前端页面 (Waiting.vue)

```vue
<template>
  <el-table :data="waitingQueue">
    <el-table-column prop="queue_number" label="排队号" />
    <el-table-column prop="patient_name" label="患者姓名" />
    <el-table-column label="操作">
      <template #default="scope">
        <!-- 用户点击这个按钮 -->
        <el-button @click="handleCall(scope.row)">呼叫</el-button>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { ref } from 'vue'
import { callPatient, getWaitingQueue } from '@/api/admin'
import { ElMessage } from 'element-plus'

const waitingQueue = ref([])

// 呼叫患者处理函数
const handleCall = async (row) => {
  try {
    // 调用API层的函数
    await callPatient({
      reg_id: row.reg_id  // 传递挂号ID
    })
    
    // 显示成功消息
    ElMessage.success(`正在呼叫 ${row.patient_name}`)
    
    // 刷新队列数据
    fetchWaitingQueue()
  } catch (error) {
    console.error('呼叫失败:', error)
  }
}

// 获取候诊队列
const fetchWaitingQueue = async () => {
  try {
    const data = await getWaitingQueue(selectedRoom.value)
    waitingQueue.value = data
  } catch (error) {
    console.error('获取队列失败:', error)
  }
}
</script>
```

#### 第2步：API层 (admin.js)

```javascript
import request from './request'

// 呼叫患者API
export function callPatient(data) {
  return request({
    url: '/admin/waiting/call',  // 请求URL
    method: 'post',               // HTTP方法
    data                          // 请求体数据
  })
}

// 获取候诊队列API
export function getWaitingQueue(waitingRoomId) {
  return request({
    url: `/admin/waiting/queue/${waitingRoomId}`,
    method: 'get'
  })
}
```

#### 第3步：Axios封装 (request.js)

```javascript
import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建axios实例
const request = axios.create({
  baseURL: 'http://localhost:5000/api',  // 后端API基础URL
  timeout: 10000                          // 超时时间
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    // 在发送请求前可以添加token等
    console.log('发送请求:', config.url)
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    // 直接返回数据部分
    return response.data
  },
  error => {
    // 统一错误处理
    const message = error.response?.data?.error || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export default request
```

#### 第4步：后端路由 (admin.py - Blueprint)

```python
from flask import Blueprint, jsonify, request
from app import db
from app.models.admin import Registration, TriageRecord
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/waiting/call', methods=['POST'])
def call_patient():
    """
    呼叫患者API
    接收前端发送的POST请求，更新数据库
    """
    try:
        # 1. 获取请求数据
        data = request.json
        reg_id = data.get('reg_id')
        
        if not reg_id:
            return jsonify({'error': 'Missing reg_id'}), 400
        
        # 2. 查询挂号记录
        reg = Registration.query.get(reg_id)
        if not reg:
            return jsonify({'error': 'Registration not found'}), 404
        
        # 3. 验证状态
        if reg.status not in ['待诊']:
            return jsonify({'error': 'Patient is not waiting'}), 409
        
        # 4. 更新挂号状态
        reg.status = '就诊中'
        
        # 5. 创建分诊记录
        triage = TriageRecord(
            patient_id=reg.patient_id,
            waiting_room_id=reg.waiting_room_id,
            room_id=schedule.room_id,
            call_status='已进入',
            triage_time=datetime.now()
        )
        db.session.add(triage)
        
        # 6. 提交到数据库
        db.session.commit()
        
        # 7. 返回成功响应
        return jsonify({
            'message': 'Patient called successfully',
            'triage_id': triage.triage_id
        })
        
    except Exception as e:
        # 发生错误时回滚事务
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
```

#### 第5步：数据模型 (admin.py - Model)

```python
from app import db
from datetime import datetime

class Registration(db.Model):
    """挂号记录表"""
    __tablename__ = 'registration'
    
    reg_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id'))
    schedule_id = db.Column(db.Integer, db.ForeignKey('schedule.schedule_id'))
    waiting_room_id = db.Column(db.Integer, db.ForeignKey('waiting_room.waiting_room_id'))
    queue_number = db.Column(db.String(10))
    status = db.Column(db.String(10), default='待诊')
    reg_time = db.Column(db.DateTime, default=datetime.now)

class TriageRecord(db.Model):
    """分诊记录表"""
    __tablename__ = 'triage_record'
    
    triage_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.patient_id'))
    waiting_room_id = db.Column(db.Integer, db.ForeignKey('waiting_room.waiting_room_id'))
    room_id = db.Column(db.Integer, db.ForeignKey('consultation_room.room_id'))
    call_status = db.Column(db.String(10))
    triage_time = db.Column(db.DateTime, default=datetime.now)
```

#### 第6步：数据库操作 (MySQL)

SQLAlchemy会自动生成并执行以下SQL：

```sql
-- 1. 查询挂号记录
SELECT * FROM registration WHERE reg_id = 123;

-- 2. 更新挂号状态
UPDATE registration 
SET status = '就诊中' 
WHERE reg_id = 123;

-- 3. 插入分诊记录
INSERT INTO triage_record (
    patient_id, 
    waiting_room_id, 
    room_id, 
    call_status, 
    triage_time
) VALUES (
    456,           -- patient_id
    1,             -- waiting_room_id
    2,             -- room_id
    '已进入',      -- call_status
    NOW()          -- triage_time
);

-- 4. 提交事务
COMMIT;
```

---

## 数据流转图解

```
┌──────────────────────────────────────────────────────────────┐
│ 1. 用户点击"呼叫"按钮                                         │
│    Waiting.vue: <el-button @click="handleCall(row)">         │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 2. 调用API函数                                                │
│    await callPatient({ reg_id: 123 })                        │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 3. Axios发送HTTP请求                                          │
│    POST http://localhost:5000/api/admin/waiting/call         │
│    Body: { "reg_id": 123 }                                   │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 4. Flask路由匹配                                              │
│    @admin_bp.route('/waiting/call', methods=['POST'])        │
│    def call_patient():                                       │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 5. 业务逻辑处理                                               │
│    - 获取参数: reg_id = request.json.get('reg_id')           │
│    - 查询数据: reg = Registration.query.get(reg_id)          │
│    - 更新状态: reg.status = '就诊中'                          │
│    - 创建记录: triage = TriageRecord(...)                    │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 6. ORM转换为SQL                                               │
│    UPDATE registration SET status = '就诊中' WHERE ...       │
│    INSERT INTO triage_record (...) VALUES (...)              │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 7. 执行SQL并提交                                              │
│    db.session.commit()                                       │
│    MySQL数据库更新                                            │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 8. 返回响应                                                   │
│    return jsonify({'message': 'Success'})                    │
└──────────────────────────────────────────────────────────────┘
                            ↓
┌──────────────────────────────────────────────────────────────┐
│ 9. 前端接收响应                                               │
│    ElMessage.success('正在呼叫...')                           │
│    fetchWaitingQueue() // 刷新列表                            │
└──────────────────────────────────────────────────────────────┘
```

---

## 管理员模块所有API接口

### 1. Dashboard API (数据总览)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/dashboard/stats` | GET | 获取统计数据 |
| `/admin/dashboard/waiting-rooms` | GET | 获取候诊室状态 |
| `/admin/dashboard/today-schedules` | GET | 获取今日排班 |

### 2. Registration API (挂号管理)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/registrations` | GET | 获取挂号列表 |
| `/admin/registrations` | POST | 新增挂号 |
| `/admin/registrations/:id` | PUT | 修改挂号 |
| `/admin/registrations/:id/cancel` | POST | 退号 |

### 3. Waiting API (候诊管理)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/waiting/queue/:id` | GET | 获取候诊队列 |
| `/admin/waiting/call` | POST | 呼叫患者 |
| `/admin/waiting/skip` | POST | 过号处理 |
| `/admin/waiting/confirm-enter` | POST | 确认进入 |
| `/admin/waiting/stats/:id` | GET | 获取统计信息 |

### 4. Schedule API (排班管理)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/schedules` | GET | 获取排班列表 |
| `/admin/schedules` | POST | 新增排班 |
| `/admin/schedules/:id` | PUT | 修改排班 |
| `/admin/schedules/:id/toggle-status` | POST | 切换状态 |
| `/admin/schedules/:id` | DELETE | 删除排班 |

### 5. 辅助数据API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/patients` | GET | 获取患者列表 |
| `/admin/schedules/available` | GET | 获取可用排班 |
| `/admin/waiting-rooms` | GET | 获取候诊室列表 |
| `/admin/departments` | GET | 获取科室列表 |
| `/admin/doctors` | GET | 获取医生列表 |
| `/admin/consultation-rooms` | GET | 获取诊室列表 |

**总计：25个API接口**

---

## 关键技术点总结

### 1. 前端如何调用后端API

```javascript
// 步骤1: 定义API函数 (admin.js)
export function callPatient(data) {
  return request({
    url: '/admin/waiting/call',
    method: 'post',
    data
  })
}

// 步骤2: 在组件中调用 (Waiting.vue)
import { callPatient } from '@/api/admin'

const handleCall = async (row) => {
  await callPatient({ reg_id: row.reg_id })
}
```

### 2. 后端如何接收请求

```python
# 步骤1: 定义路由
@admin_bp.route('/waiting/call', methods=['POST'])
def call_patient():
    # 步骤2: 获取请求数据
    data = request.json
    reg_id = data.get('reg_id')
    
    # 步骤3: 处理业务逻辑
    # ...
    
    # 步骤4: 返回响应
    return jsonify({'message': 'Success'})
```

### 3. ORM如何操作数据库

```python
# 查询
reg = Registration.query.get(123)
# SQL: SELECT * FROM registration WHERE reg_id = 123

# 更新
reg.status = '就诊中'
db.session.commit()
# SQL: UPDATE registration SET status = '就诊中' WHERE reg_id = 123

# 插入
new_reg = Registration(patient_id=456, status='待诊')
db.session.add(new_reg)
db.session.commit()
# SQL: INSERT INTO registration (...) VALUES (...)

# 删除
db.session.delete(reg)
db.session.commit()
# SQL: DELETE FROM registration WHERE reg_id = 123
```

### 4. 事务管理

```python
try:
    # 开始事务（自动）
    reg.status = '就诊中'
    triage = TriageRecord(...)
    db.session.add(triage)
    
    # 提交事务
    db.session.commit()
    
except Exception as e:
    # 失败时回滚
    db.session.rollback()
    raise e
```

---

## 完整的文件结构

```
Hospital_System-dev/
├── client/                          # 前端
│   ├── src/
│   │   ├── views/
│   │   │   └── Admin/              # 管理员页面
│   │   │       ├── AdminLayout.vue  # 主布局
│   │   │       ├── Dashboard.vue    # 数据总览
│   │   │       ├── Registration.vue # 挂号管理
│   │   │       ├── Waiting.vue      # 候诊管理
│   │   │       └── Schedule.vue     # 排班管理
│   │   ├── api/
│   │   │   ├── request.js          # Axios封装
│   │   │   └── admin.js            # 管理员API (25个接口)
│   │   └── router/
│   │       └── index.js            # 路由配置
│   └── package.json
│
├── server/                          # 后端
│   ├── app/
│   │   ├── blueprints/
│   │   │   └── admin.py            # 管理员Blueprint (25个端点)
│   │   ├── models/
│   │   │   └── admin.py            # 数据模型 (11个模型)
│   │   └── __init__.py             # Flask应用初始化
│   ├── config.py                   # 配置文件
│   └── run.py                      # 启动文件
│
└── database/                        # 数据库
    ├── 00_base.sql                 # 基础表
    ├── 01_patient.sql              # 患者表
    ├── 02_doctor.sql               # 医生表
    └── 03_admin.sql                # 测试数据
```

---

## 总结

**页面操作如何修改数据库的完整流程**：

1. **用户操作** → 点击按钮触发事件
2. **Vue组件** → 调用API函数
3. **API层** → 使用Axios发送HTTP请求
4. **Axios** → 请求拦截器处理后发送到后端
5. **Flask** → 路由匹配到对应的Blueprint函数
6. **Blueprint** → 执行业务逻辑，调用ORM
7. **SQLAlchemy ORM** → 将Python对象操作转换为SQL语句
8. **MySQL** → 执行SQL，更新数据库
9. **响应返回** → 后端返回JSON响应
10. **前端更新** → 显示消息，刷新页面数据

**关键技术**：
- 前端：Vue 3 + Element Plus + Axios
- 后端：Flask + SQLAlchemy + PyMySQL
- 数据库：MySQL
- 架构：前后端分离 + RESTful API + MVC模式

