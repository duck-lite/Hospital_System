# Admin 模块快速启动指南

## 🚀 5分钟快速启动

### 步骤1: 确保数据库已初始化

```bash
# 连接到MySQL
mysql -u root -p

# 创建数据库（如果还没有）
CREATE DATABASE IF NOT EXISTS hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 导入数据库结构
USE hospital_system;
SOURCE database/00_base.sql;
SOURCE database/01_patient.sql;
SOURCE database/02_doctor.sql;
SOURCE database/03_admin.sql;
```

### 步骤2: 配置数据库连接

编辑 `server/config.py`，修改数据库密码：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'
```

### 步骤3: 安装Python依赖

```bash
cd server
pip install flask flask-sqlalchemy flask-cors pymysql
```

### 步骤4: 启动后端服务

```bash
cd server
python run.py
```

看到以下输出表示成功：
```
 * Running on http://127.0.0.1:5000
```

### 步骤5: 测试API接口

打开新终端，运行测试脚本：

```bash
cd server
python test_admin_api.py
```

### 步骤6: 启动前端服务

```bash
cd client
npm install
npm run dev
```

访问: `http://localhost:5173/admin/dashboard`

---

## 📋 API接口快速参考

### Dashboard（数据总览）
```
GET /api/admin/dashboard/stats              # 统计数据
GET /api/admin/dashboard/waiting-rooms      # 候诊室状态
GET /api/admin/dashboard/today-schedules    # 今日排班
```

### Registration（挂号管理）
```
GET  /api/admin/registrations               # 获取挂号列表
POST /api/admin/registrations               # 新增挂号
PUT  /api/admin/registrations/<id>          # 修改挂号
POST /api/admin/registrations/<id>/cancel   # 退号
```

### Waiting（候诊与分诊）
```
GET  /api/admin/waiting/queue/<room_id>     # 获取候诊队列
POST /api/admin/waiting/call                # 呼叫患者
POST /api/admin/waiting/skip                # 过号处理
POST /api/admin/waiting/confirm-enter       # 确认进入
GET  /api/admin/waiting/stats/<room_id>     # 统计信息
```

### Schedule（排班管理）
```
GET    /api/admin/schedules                 # 获取排班列表
POST   /api/admin/schedules                 # 新增排班
PUT    /api/admin/schedules/<id>            # 修改排班
POST   /api/admin/schedules/<id>/toggle-status  # 切换状态
DELETE /api/admin/schedules/<id>            # 删除排班
```

### 辅助数据
```
GET /api/admin/patients                     # 患者列表
GET /api/admin/schedules/available          # 可用排班
GET /api/admin/waiting-rooms                # 候诊室列表
GET /api/admin/departments                  # 科室列表
GET /api/admin/doctors                      # 医生列表
GET /api/admin/consultation-rooms           # 诊室列表
```

---

## 🧪 快速测试

### 使用curl测试

```bash
# 1. 获取统计数据
curl http://localhost:5000/api/admin/dashboard/stats

# 2. 获取患者列表
curl http://localhost:5000/api/admin/patients

# 3. 获取可用排班
curl http://localhost:5000/api/admin/schedules/available

# 4. 新增挂号
curl -X POST http://localhost:5000/api/admin/registrations \
  -H "Content-Type: application/json" \
  -d '{"patient_id":1,"schedule_id":1,"waiting_room_id":1}'
```

### 使用Postman测试

1. 导入以下环境变量：
   - `base_url`: `http://localhost:5000/api/admin`

2. 创建请求集合，测试所有接口

---

## 🐛 常见问题快速解决

### 问题1: 端口被占用
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <进程ID> /F

# Linux/Mac
lsof -i :5000
kill -9 <进程ID>
```

### 问题2: 数据库连接失败
```bash
# 检查MySQL是否运行
# Windows
net start mysql

# Linux/Mac
sudo systemctl start mysql
```

### 问题3: 模块导入错误
```bash
# 确保在server目录下运行
cd server
python run.py
```

### 问题4: CORS跨域错误
确保 `server/app/__init__.py` 中已启用CORS：
```python
from flask_cors import CORS
CORS(app)
```

---

## 📚 详细文档

- **完整API文档**: `server/app/blueprints/ADMIN_API.md`
- **前端集成指南**: `client/src/views/Admin/API_INTEGRATION.md`
- **完整实现文档**: `server/app/blueprints/ADMIN_README.md`

---

## ✅ 验证清单

- [ ] 数据库已创建并初始化
- [ ] 数据库连接配置正确
- [ ] Python依赖已安装
- [ ] 后端服务启动成功（端口5000）
- [ ] API测试脚本运行成功
- [ ] 前端服务启动成功（端口5173）
- [ ] 可以访问管理系统页面

---

**开发者**: 洪澍雨  
**日期**: 2026-01-20

