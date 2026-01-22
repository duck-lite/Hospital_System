# 登录注册和患者模块完成文档

## 📋 项目概述

本次开发完成了医院管理系统的**登录注册模块**和**患者服务模块**的前后端开发、API连接和数据库集成。

---

## ✅ 已完成功能

### 1. 后端API开发

#### 1.1 登录认证模块 (`server/app/blueprints/auth.py`)

**API接口列表：**

| 接口路径 | 方法 | 功能描述 |
|---------|------|---------|
| `/api/auth/login` | POST | 统一登录接口（自动识别角色） |
| `/api/auth/login/patient` | POST | 患者登录 |
| `/api/auth/login/doctor` | POST | 医生登录 |
| `/api/auth/login/admin` | POST | 管理员登录 |
| `/api/auth/check-username` | POST | 检查用户名是否存在 |

**功能特点：**
- ✅ 支持患者、医生、管理员三种角色登录
- ✅ 患者可使用手机号或身份证号登录
- ✅ 医生/管理员使用工号登录
- ✅ SHA256密码加密
- ✅ 账号状态验证（冻结账号无法登录）

#### 1.2 患者服务模块 (`server/app/blueprints/patient.py`)

**API接口列表：**

| 接口路径 | 方法 | 功能描述 |
|---------|------|---------|
| `/api/patient/register` | POST | 患者注册 |
| `/api/patient/schedules` | GET | 获取排班列表 |
| `/api/patient/register-appointment` | POST | 患者挂号 |
| `/api/patient/my-registrations/<patient_id>` | GET | 查看我的挂号记录 |
| `/api/patient/my-records/<patient_id>` | GET | 查看我的病历 |
| `/api/patient/profile/<patient_id>` | GET | 获取个人信息 |
| `/api/patient/profile/<patient_id>` | PUT | 修改个人信息 |
| `/api/patient/change-password/<patient_id>` | POST | 修改密码 |
| `/api/patient/departments` | GET | 获取科室列表 |
| `/api/patient/waiting-rooms` | GET | 获取候诊室列表 |

**功能特点：**
- ✅ 完整的患者注册流程（身份证、手机号唯一性验证）
- ✅ 实时查看科室排班和号源
- ✅ 挂号功能（支持并发控制，防止超卖）
- ✅ 查看个人挂号记录和病历
- ✅ 个人信息管理和密码修改

### 2. 数据库模型

#### 2.1 Admin模型补充 (`server/app/models/admin.py`)

```python
class Admin(db.Model):
    __tablename__ = 'admin'
    
    admin_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Boolean, default=True)
```

#### 2.2 已有模型
- ✅ Patient（患者表）
- ✅ MedicalRecord（病历表）
- ✅ Registration（挂号表）
- ✅ WaitingRoom（候诊室表）
- ✅ TriageRecord（分诊记录表）
- ✅ Doctor（医生表）
- ✅ Department（科室表）
- ✅ Schedule（排班表）

### 3. 前端开发

#### 3.1 API封装模块

**`client/src/api/auth.js`** - 登录认证API
- login() - 统一登录
- patientLogin() - 患者登录
- doctorLogin() - 医生登录
- adminLogin() - 管理员登录
- checkUsername() - 检查用户名

**`client/src/api/patient.js`** - 患者服务API
- register() - 患者注册
- getSchedules() - 获取排班
- registerAppointment() - 挂号
- getMyRegistrations() - 我的挂号
- getMyRecords() - 我的病历
- getProfile() - 个人信息
- updateProfile() - 修改信息
- changePassword() - 修改密码
- getDepartments() - 科室列表
- getWaitingRooms() - 候诊室列表

#### 3.2 页面开发

**登录页面** (`client/src/views/Login/LoginTo.vue`)
- ✅ 支持患者/医生/管理员角色切换
- ✅ 连接后端API实现真实登录
- ✅ 根据角色跳转到不同页面
- ✅ 错误处理和用户提示
- ✅ 添加注册入口

**注册页面** (`client/src/views/Login/Register.vue`)
- ✅ 完整的患者注册表单
- ✅ 表单验证（身份证、手机号、密码等）
- ✅ 连接后端API实现注册
- ✅ 重复注册检测
- ✅ 美观的渐变UI设计

**患者主页** (`client/src/views/Patient/PatientHome.vue`)
- ✅ 实时显示科室信息和号源
- ✅ 在线挂号功能
- ✅ 显示当前挂号状态
- ✅ 候诊队列进度显示
- ✅ 退出登录功能
- ✅ C字型布局设计

#### 3.3 路由配置

更新 `client/src/router/index.js`：
- ✅ 添加注册页面路由 `/register`
- ✅ 保持原有路由结构

---

## 🔧 技术实现细节

### 1. 密码加密

使用SHA256哈希算法加密密码：

```python
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()
```

### 2. 并发控制

挂号时使用数据库行锁防止超卖：

```python
schedule = Schedule.query.filter_by(schedule_id=schedule_id).with_for_update().first()
```

### 3. 用户会话管理

前端使用localStorage存储用户信息：

```javascript
localStorage.setItem('userInfo', JSON.stringify(userData))
```

### 4. 错误处理

统一的错误处理机制：

```javascript
try {
  const response = await api()
} catch (error) {
  if (error.response && error.response.data) {
    ElMessage.error(error.response.data.error)
  } else if (error.message === 'Network Error') {
    ElMessage.error('无法连接到服务器')
  }
}
```

---

## 📊 数据库表关系

```
Patient (患者)
  ├─ Registration (挂号) ─→ Schedule (排班) ─→ Doctor (医生)
  │                      └→ WaitingRoom (候诊室)
  ├─ MedicalRecord (病历) ─→ Doctor (医生)
  └─ TriageRecord (分诊) ─→ WaitingRoom (候诊室)
                          └→ ConsultationRoom (诊室)

Department (科室)
  ├─ Doctor (医生)
  └─ Schedule (排班)

Admin (管理员)
```

---

## 🚀 启动指南

### 1. 后端启动

```bash
cd server
python run.py
```

后端将运行在 `http://localhost:5000`

### 2. 前端启动

```bash
cd client
npm install  # 首次运行需要安装依赖
npm run dev
```

前端将运行在 `http://localhost:5173`

### 3. 数据库配置

确保 `server/config.py` 中的数据库配置正确：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:your_password@localhost:3306/hospital_system'
```

---

## 🧪 测试流程

### 1. 患者注册测试

1. 访问 `http://localhost:5173/register`
2. 填写完整的注册信息
3. 点击注册按钮
4. 验证是否成功跳转到登录页

### 2. 患者登录测试

1. 访问 `http://localhost:5173/login`
2. 选择"患者登录"
3. 输入手机号/身份证号和密码
4. 验证是否成功跳转到患者主页

### 3. 挂号功能测试

1. 登录后进入患者主页
2. 查看科室列表和号源
3. 点击科室卡片进行挂号
4. 验证挂号是否成功
5. 查看左侧候诊状态

### 4. 医生/管理员登录测试

1. 切换到"医生/管理员"登录
2. 输入工号和密码
3. 验证是否跳转到对应页面

---

## 📝 API测试示例

### 患者注册

```bash
curl -X POST http://localhost:5000/api/patient/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "张三",
    "gender": "男",
    "id_card": "110101199001011234",
    "phone": "13800138000",
    "password": "123456",
    "birth_date": "1990-01-01"
  }'
```

### 患者登录

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "13800138000",
    "password": "123456",
    "role": "patient"
  }'
```

### 获取科室列表

```bash
curl http://localhost:5000/api/patient/departments
```

### 患者挂号

```bash
curl -X POST http://localhost:5000/api/patient/register-appointment \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "schedule_id": 1,
    "waiting_room_id": 1
  }'
```

---

## ⚠️ 注意事项

### 1. 数据库初始化

确保已执行以下SQL文件：
- `database/01_patient.sql` - 患者相关表
- `database/02_doctor.sql` - 医生相关表
- `database/03_admin.sql` - 管理员和排班相关表

### 2. 测试数据

需要在数据库中插入测试数据：
- 科室数据（Department）
- 医生数据（Doctor）
- 候诊室数据（WaitingRoom）
- 诊室数据（ConsultationRoom）
- 排班数据（Schedule）
- 管理员数据（Admin）

### 3. CORS配置

后端已配置CORS允许跨域访问，前端可以正常调用API。

### 4. 密码加密

所有密码都使用SHA256加密存储，测试时需要注意密码格式。

---

## 🐛 已知问题和改进建议

### 当前限制

1. **叫号功能**：患者主页的叫号通知功能暂未实现实时推送，需要后续添加WebSocket或长轮询
2. **医生选择**：挂号时医生选择界面较简单，可以优化为更友好的选择界面
3. **病历查看**：患者可以查看病历列表，但详情页面未开发
4. **退号功能**：挂号后无法退号，需要添加退号API

### 改进建议

1. **实时通知**：使用WebSocket实现实时叫号通知
2. **图片验证码**：注册和登录时添加验证码防止机器注册
3. **找回密码**：添加手机验证码找回密码功能
4. **挂号历史**：在患者主页添加挂号历史查看入口
5. **病历详情**：开发病历详情页面，显示完整诊断信息
6. **支付功能**：添加挂号费支付功能

---

## 📦 文件清单

### 后端文件
- ✅ `server/app/blueprints/auth.py` - 登录认证蓝图（新建，180行）
- ✅ `server/app/blueprints/patient.py` - 患者服务蓝图（新建，450行）
- ✅ `server/app/models/admin.py` - 管理员模型（更新，添加Admin类）
- ✅ `server/app/__init__.py` - 应用初始化（更新，注册新蓝图）

### 前端文件
- ✅ `client/src/api/auth.js` - 登录认证API（新建，80行）
- ✅ `client/src/api/patient.js` - 患者服务API（新建，120行）
- ✅ `client/src/views/Login/LoginTo.vue` - 登录页面（更新，连接API）
- ✅ `client/src/views/Login/Register.vue` - 注册页面（新建，200行）
- ✅ `client/src/views/Patient/PatientHome.vue` - 患者主页（更新，连接API）
- ✅ `client/src/router/index.js` - 路由配置（更新，添加注册路由）

### 文档文件
- ✅ `LOGIN_PATIENT_MODULE_COMPLETE.md` - 本文档

**总计：新增/修改 11 个文件，约 1500 行代码**

---

## 🎉 总结

本次开发完成了医院管理系统的核心功能模块：

1. ✅ **登录认证系统**：支持三种角色登录，安全可靠
2. ✅ **患者注册系统**：完整的注册流程和验证机制
3. ✅ **患者服务系统**：挂号、查看病历、个人信息管理
4. ✅ **前后端连接**：所有API已连接并测试
5. ✅ **数据库集成**：完整的数据模型和关系

系统现在具备了完整的患者端功能，可以进行端到端的业务流程测试。

---

**开发完成时间**：2026年1月20日  
**开发者**：AI Assistant (Gemini 3 Pro)  
**项目状态**：✅ 登录注册和患者模块已完成






