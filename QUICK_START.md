# 登录注册和患者模块 - 快速开始指南

## 📋 前置准备

### 1. 数据库配置

确保MySQL数据库已安装并运行。

#### 创建数据库

```sql
CREATE DATABASE hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE hospital_system;
```

#### 执行SQL文件（按顺序）

```bash
# 进入database目录
cd database

# 执行SQL文件（按顺序）
mysql -u root -p hospital_system < 00_base.sql
mysql -u root -p hospital_system < 01_patient.sql
mysql -u root -p hospital_system < 02_doctor.sql
mysql -u root -p hospital_system < 03_admin.sql

# 插入测试数据
mysql -u root -p hospital_system < test_data.sql
```

### 2. 后端配置

#### 修改数据库密码

编辑 `server/config.py`，修改数据库密码：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'
```

#### 安装依赖

```bash
cd server
pip install -r requirements.txt
```

如果没有 `requirements.txt`，手动安装：

```bash
pip install flask flask-sqlalchemy flask-cors pymysql
```

### 3. 前端配置

```bash
cd client
npm install
```

---

## 🚀 启动系统

### 1. 启动后端

```bash
cd server
python run.py
```

后端将运行在：`http://localhost:5000`

### 2. 启动前端

```bash
cd client
npm run dev
```

前端将运行在：`http://localhost:5173`

---

## 🧪 测试流程

### 方式一：使用测试脚本（推荐）

```bash
# 在项目根目录
python test_api.py
```

这个脚本会自动测试所有API接口。

### 方式二：手动测试

#### 1. 测试患者注册

访问：`http://localhost:5173/register`

填写信息：
- 姓名：张三
- 性别：男
- 身份证号：110101199003033333
- 手机号：13900139000
- 出生日期：1990-03-03
- 密码：123456
- 确认密码：123456

点击"注册"按钮。

#### 2. 测试患者登录

访问：`http://localhost:5173/login`

选择"患者登录"：
- 账号：13900139000（或身份证号）
- 密码：123456

点击"进入患者端"。

#### 3. 测试挂号功能

登录后自动跳转到患者主页：
1. 查看科室列表和号源
2. 点击任意科室卡片
3. 确认挂号
4. 查看左侧候诊状态

#### 4. 测试医生登录

返回登录页，选择"医生登录"：
- 账号：1（医生工号）
- 密码：123456

#### 5. 测试管理员登录

返回登录页，选择"管理员登录"：
- 账号：admin（管理员账号）
- 密码：123456

---

## 📊 测试账号

### 患者账号

| 手机号 | 身份证号 | 密码 | 姓名 |
|--------|---------|------|------|
| 13800138001 | 110101199001011111 | 123456 | 测试患者1 |
| 13800138002 | 110101199002022222 | 123456 | 测试患者2 |

### 医生账号

| 工号 | 密码 | 姓名 | 科室 |
|------|------|------|------|
| 1 | 123456 | 张医生 | 内科 |
| 2 | 123456 | 李医生 | 内科 |
| 3 | 123456 | 王医生 | 外科 |
| 4 | 123456 | 赵医生 | 儿科 |
| 5 | 123456 | 刘医生 | 眼科 |

### 管理员账号

| 账号 | 密码 | 角色 |
|------|------|------|
| admin | 123456 | 系统管理员 |
| admin2 | 123456 | 系统管理员 |

**注意**：
- 患者密码都是 `123456`，已使用SHA256加密存储
- 医生密码都是 `123456`，已使用SHA256加密存储
- 管理员 `admin` 使用明文密码 `123456`
- 管理员 `admin2` 使用SHA256加密密码

---

## 🔍 API接口测试

### 使用curl测试

#### 1. 患者注册

```bash
curl -X POST http://localhost:5000/api/patient/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试用户",
    "gender": "男",
    "id_card": "110101199004044444",
    "phone": "13700137000",
    "password": "123456",
    "birth_date": "1990-04-04"
  }'
```

#### 2. 患者登录

```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "13700137000",
    "password": "123456",
    "role": "patient"
  }'
```

#### 3. 获取科室列表

```bash
curl http://localhost:5000/api/patient/departments
```

#### 4. 获取排班列表

```bash
curl http://localhost:5000/api/patient/schedules
```

#### 5. 患者挂号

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

## ⚠️ 常见问题

### 1. 无法连接数据库

**错误信息**：`(1045, "Access denied for user 'root'@'localhost'")`

**解决方法**：
- 检查 `server/config.py` 中的数据库密码是否正确
- 确保MySQL服务已启动

### 2. 前端无法连接后端

**错误信息**：`Network Error`

**解决方法**：
- 确保后端服务已启动（`python run.py`）
- 检查后端是否运行在 `http://localhost:5000`
- 检查防火墙设置

### 3. 模块导入错误

**错误信息**：`Cannot find module '@/api/auth'`

**解决方法**：
- 确保已安装axios：`npm install axios`
- 检查 `vite.config.js` 中的路径别名配置

### 4. 挂号失败

**错误信息**：`No quota left`

**解决方法**：
- 检查数据库中是否有今天的排班数据
- 重新执行 `test_data.sql` 插入排班数据

### 5. 登录后页面空白

**解决方法**：
- 打开浏览器控制台查看错误信息
- 检查是否有测试数据（科室、排班等）
- 确保后端API正常响应

---

## 📝 开发说明

### 密码加密

系统使用SHA256加密密码。如果需要手动插入用户数据，使用以下Python代码生成密码：

```python
import hashlib
password = "123456"
hashed = hashlib.sha256(password.encode()).hexdigest()
print(hashed)
# 输出: 8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92
```

### API基础URL

- 后端：`http://localhost:5000/api`
- 认证模块：`/api/auth`
- 患者模块：`/api/patient`
- 医生模块：`/api/doctor`
- 管理员模块：`/api/admin`

### 前端路由

- 登录页：`/login`
- 注册页：`/register`
- 患者主页：`/patient`
- 医生工作站：`/doctor`
- 管理员系统：`/admin`

---

## 📚 相关文档

- [完整功能文档](LOGIN_PATIENT_MODULE_COMPLETE.md)
- [需求分析](需求分析.md)
- [数据库设计](database/)

---

## 🎯 下一步计划

- [ ] 实现实时叫号通知（WebSocket）
- [ ] 添加病历详情页面
- [ ] 实现退号功能
- [ ] 添加支付功能
- [ ] 优化医生选择界面
- [ ] 添加图片验证码
- [ ] 实现找回密码功能

---

## 💡 技术支持

如有问题，请查看：
1. 控制台错误信息
2. 后端日志输出
3. 数据库数据是否正确
4. API响应状态码

**祝测试顺利！** 🎉

