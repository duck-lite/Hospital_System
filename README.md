# 医院挂号与病历管理系统

## 📋 项目简介

这是一个基于 **Flask + Vue.js + MySQL** 的医院管理系统，实现了挂号、病历管理、AI影像分析等功能。

### 核心功能模块

- ✅ **登录认证系统**：支持患者、医生、管理员三种角色登录
- ✅ **患者服务模块**：在线注册、挂号、查看病历、个人信息管理
- ✅ **医生工作站**：候诊队列管理、电子病历、AI影像分析
- ✅ **管理员系统**：排班管理、挂号管理、分诊管理、数据统计

---

## 🚀 快速开始

### 1. 环境要求

- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### 2. 数据库初始化

```bash
# 创建数据库
mysql -u root -p -e "CREATE DATABASE hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"

# 执行SQL文件（按顺序）
cd database
mysql -u root -p hospital_system < 00_base.sql
mysql -u root -p hospital_system < 01_patient.sql
mysql -u root -p hospital_system < 02_doctor.sql
mysql -u root -p hospital_system < 03_admin.sql
mysql -u root -p hospital_system < test_data.sql
```

### 3. 后端启动

```bash
cd server

# 修改 config.py 中的数据库密码
# SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'

# 安装依赖
pip install flask flask-sqlalchemy flask-cors pymysql

# 启动服务
python run.py
```

后端运行在：`http://localhost:5000`

### 4. 前端启动

```bash
cd client

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端运行在：`http://localhost:5173`

---

## 📚 详细文档

- [快速开始指南](QUICK_START.md) - 详细的安装和测试步骤
- [登录注册和患者模块文档](LOGIN_PATIENT_MODULE_COMPLETE.md) - 完整功能说明
- [需求分析](需求分析.md) - 系统需求和设计

---

## 🧪 测试账号

### 患者账号
- 手机号：`13800138001` / 密码：`123456`
- 手机号：`13800138002` / 密码：`123456`

### 医生账号
- 工号：`1` / 密码：`123456` (张医生 - 内科)
- 工号：`2` / 密码：`123456` (李医生 - 内科)

### 管理员账号
- 账号：`admin` / 密码：`123456`
- 账号：`admin2` / 密码：`123456`

---

## 🔧 技术栈

### 后端
- Flask - Web框架
- SQLAlchemy - ORM
- MySQL - 数据库
- Flask-CORS - 跨域支持

### 前端
- Vue 3 - 前端框架
- Element Plus - UI组件库
- Axios - HTTP客户端
- Vue Router - 路由管理

---

## 📂 项目结构

```
Hospital_System-dev/
├── server/                 # 后端代码
│   ├── app/
│   │   ├── blueprints/    # API蓝图
│   │   │   ├── auth.py    # 登录认证
│   │   │   ├── patient.py # 患者服务
│   │   │   ├── doctor.py  # 医生工作站
│   │   │   └── admin.py   # 管理员系统
│   │   └── models/        # 数据模型
│   │       ├── patient.py
│   │       ├── doctor.py
│   │       └── admin.py
│   ├── config.py          # 配置文件
│   └── run.py             # 启动文件
├── client/                # 前端代码
│   ├── src/
│   │   ├── api/          # API封装
│   │   ├── views/        # 页面组件
│   │   │   ├── Login/    # 登录注册
│   │   │   ├── Patient/  # 患者端
│   │   │   ├── Doctor/   # 医生端
│   │   │   └── Admin/    # 管理员端
│   │   └── router/       # 路由配置
│   └── package.json
├── database/             # 数据库脚本
│   ├── 01_patient.sql
│   ├── 02_doctor.sql
│   ├── 03_admin.sql
│   └── test_data.sql
├── test_api.py          # API测试脚本
└── README.md
```

---

## 🎯 功能特点

### 患者端
- ✅ 在线注册（身份证、手机号实名认证）
- ✅ 查看科室和医生排班
- ✅ 在线挂号（支持并发控制）
- ✅ 查看挂号记录和候诊状态
- ✅ 查看历史病历
- ✅ 个人信息管理

### 医生端
- ✅ 查看候诊队列
- ✅ 呼叫患者（并发锁控制）
- ✅ 录入电子病历
- ✅ 上传医学影像
- ✅ AI辅助诊断

### 管理员端
- ✅ 医生排班管理
- ✅ 挂号管理
- ✅ 分诊管理
- ✅ 数据统计和报表

---

## 🔒 安全特性

- ✅ SHA256密码加密
- ✅ 数据库事务保证数据一致性
- ✅ 并发控制防止超卖
- ✅ 账号状态验证
- ✅ 前后端数据验证

---

## 📊 数据库设计

系统包含以下核心表：

- `patient` - 患者信息
- `doctor` - 医生信息
- `admin` - 管理员信息
- `department` - 科室信息
- `schedule` - 医生排班
- `registration` - 挂号记录
- `medical_record` - 病历记录
- `waiting_room` - 候诊室
- `triage_record` - 分诊记录

详见 `database/` 目录下的SQL文件。

---

## 🧪 API测试

使用提供的测试脚本：

```bash
python test_api.py
```

或使用curl手动测试：

```bash
# 患者注册
curl -X POST http://localhost:5000/api/patient/register \
  -H "Content-Type: application/json" \
  -d '{"name":"张三","gender":"男","id_card":"110101199001011234","phone":"13800138000","password":"123456","birth_date":"1990-01-01"}'

# 患者登录
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"13800138000","password":"123456","role":"patient"}'
```

---

## ⚠️ 常见问题

### 数据库连接失败
- 检查 `server/config.py` 中的数据库密码
- 确保MySQL服务已启动

### 前端无法连接后端
- 确保后端服务已启动
- 检查端口是否被占用

### 挂号失败
- 检查数据库中是否有今天的排班数据
- 重新执行 `test_data.sql`

详见 [快速开始指南](QUICK_START.md)

---

## 👥 开发团队

- 徐星航 - 医生工作站模块
- 洪澍雨 - 管理员系统模块
- 陈鹏 - 患者服务模块

---

## 📝 开发日志

- 2026-01-20：完成登录注册和患者模块
- 2026-01-19：完成管理员模块
- 2026-01-18：完成医生工作站模块

---

## 📄 许可证

本项目仅用于学习和研究目的。

---

**祝使用愉快！** 🎉


