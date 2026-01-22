# 登录功能更新说明

## 📋 更新内容

本次更新将登录页面的"医生/管理员"选项分离为独立的"医生登录"和"管理员登录"，并修正了admin表的数据模型以匹配实际数据库结构。

---

## 🔄 主要变更

### 1. 前端变更

#### 登录页面 (`client/src/views/Login/LoginTo.vue`)

**变更前：**
- 两个角色选项：患者登录、医生/管理员

**变更后：**
- 三个角色选项：患者登录、医生登录、管理员登录

**界面改进：**
- 根据选择的角色显示不同的输入提示
  - 患者：请输入手机号或身份证号
  - 医生：请输入医生工号
  - 管理员：请输入管理员账号
- 登录按钮文字动态变化
  - 患者：进入患者端
  - 医生：进入医生工作站
  - 管理员：进入管理系统

### 2. 后端变更

#### Admin模型 (`server/app/models/admin.py`)

**变更前：**
```python
class Admin(db.Model):
    __tablename__ = 'admin'
    
    admin_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Boolean, default=True)
```

**变更后：**
```python
class Admin(db.Model):
    __tablename__ = 'sys_admin'
    
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('sys_role.role_id'), default=1)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
```

**新增模型：**
```python
class SysRole(db.Model):
    __tablename__ = 'sys_role'
    
    role_id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(20), nullable=False)
    description = db.Column(db.String(100))
```

#### 管理员登录API (`server/app/blueprints/auth.py`)

**变更前：**
- 使用工号（admin_id）登录
- 需要将username转换为整数
- 检查status字段

**变更后：**
- 使用username登录
- 直接使用字符串查询
- 支持明文和加密密码（兼容性处理）
- 移除status检查（新表结构没有此字段）

### 3. 数据库变更

#### 表结构

**原表名：** `admin`  
**新表名：** `sys_admin`

**字段变更：**

| 原字段 | 新字段 | 类型 | 说明 |
|--------|--------|------|------|
| admin_id | admin_id | int | 主键（保持不变） |
| name | username | varchar(50) | 改为用户名 |
| password | password | varchar(255) | 密码（保持不变） |
| status | role_id | int | 改为角色ID |
| - | created_at | timestamp | 新增创建时间 |

#### 新增表：sys_role

```sql
CREATE TABLE `sys_role` (
  `role_id` int NOT NULL AUTO_INCREMENT,
  `role_name` varchar(20) NOT NULL,
  `description` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`role_id`)
);
```

### 4. 测试数据变更

**变更前：**
```sql
INSERT INTO `admin` (`admin_id`, `name`, `password`, `status`) VALUES 
(1, '系统管理员', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1);
```

**变更后：**
```sql
INSERT INTO `sys_admin` (`username`, `password`, `role_id`) VALUES 
('admin', '123456', 1),
('admin2', '8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92', 1);

INSERT INTO `sys_role` (`role_id`, `role_name`, `description`) VALUES 
(1, 'admin', '系统管理员'),
(2, 'doctor', '医务人员'),
(3, 'patient', '就诊患者');
```

---

## 🧪 测试账号更新

### 管理员登录

| 账号 | 密码 | 密码类型 |
|------|------|----------|
| admin | 123456 | 明文 |
| admin2 | 123456 | SHA256加密 |

### 医生登录

| 工号 | 密码 | 姓名 |
|------|------|------|
| 1 | 123456 | 张医生 |
| 2 | 123456 | 李医生 |

### 患者登录

| 手机号 | 密码 | 姓名 |
|--------|------|------|
| 13800138001 | 123456 | 测试患者1 |
| 13800138002 | 123456 | 测试患者2 |

---

## 🚀 如何更新

### 1. 重新初始化数据库

```bash
# 删除旧数据库（可选，如果要保留数据请跳过）
mysql -u root -p -e "DROP DATABASE IF EXISTS hospital_system;"

# 创建新数据库
mysql -u root -p -e "CREATE DATABASE hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"

# 按顺序执行SQL文件
cd database
mysql -u root -p hospital_system < 00_base.sql
mysql -u root -p hospital_system < 01_patient.sql
mysql -u root -p hospital_system < 02_doctor.sql
mysql -u root -p hospital_system < 03_admin.sql
mysql -u root -p hospital_system < test_data.sql
```

### 2. 重启后端服务

```bash
cd server
python run.py
```

### 3. 清除前端缓存

```bash
cd client
# 清除node_modules（可选）
rm -rf node_modules
npm install

# 启动前端
npm run dev
```

### 4. 测试登录功能

访问 `http://localhost:5173/login`

**测试步骤：**

1. **患者登录**
   - 选择"患者登录"
   - 输入：13800138001 / 123456
   - 应跳转到患者主页

2. **医生登录**
   - 选择"医生登录"
   - 输入：1 / 123456
   - 应跳转到医生工作站

3. **管理员登录**
   - 选择"管理员登录"
   - 输入：admin / 123456
   - 应跳转到管理员系统

---

## 📝 API变更

### 管理员登录API

**端点：** `POST /api/auth/login/admin`

**请求参数：**
```json
{
  "username": "admin",
  "password": "123456"
}
```

**响应示例：**
```json
{
  "message": "Login successful",
  "role": "admin",
  "user_id": 1,
  "username": "admin"
}
```

**变更说明：**
- 参数从 `admin_id` 改为 `username`
- 响应中返回 `username` 而不是 `name`
- 移除了 `status` 检查

---

## ⚠️ 注意事项

### 1. 密码兼容性

管理员登录API现在支持两种密码格式：
- 明文密码（如：123456）
- SHA256加密密码（如：8d969eef6ecad3c29a3a629280e686cf0c3f5d5a86aff3ca12020c923adc6c92）

系统会先尝试加密比对，如果失败则尝试明文比对。

### 2. 数据迁移

如果已有旧的admin表数据，需要手动迁移：

```sql
-- 备份旧数据
CREATE TABLE admin_backup AS SELECT * FROM admin;

-- 迁移到新表
INSERT INTO sys_admin (username, password, role_id)
SELECT 
  CONCAT('admin', admin_id) as username,
  password,
  1 as role_id
FROM admin_backup;
```

### 3. 前端缓存

如果登录后仍显示旧界面，请：
- 清除浏览器缓存
- 使用无痕模式测试
- 检查localStorage中的userInfo

---

## 🐛 已知问题

### 问题1：管理员登录后跳转错误

**原因：** 前端路由配置可能需要更新

**解决：** 检查 `client/src/router/index.js` 中的管理员路由配置

### 问题2：密码验证失败

**原因：** 数据库中的密码格式不匹配

**解决：** 
- 检查数据库中的密码是明文还是加密
- 使用 `admin` 账号（明文密码）测试
- 或使用 `admin2` 账号（加密密码）测试

---

## 📚 相关文件

### 已修改的文件

- ✅ `client/src/views/Login/LoginTo.vue` - 登录页面
- ✅ `server/app/models/admin.py` - Admin模型
- ✅ `server/app/blueprints/auth.py` - 登录API
- ✅ `database/test_data.sql` - 测试数据
- ✅ `test_api.py` - API测试脚本
- ✅ `QUICK_START.md` - 快速开始指南
- ✅ `README.md` - 项目说明

### 新增的文件

- ✅ `LOGIN_UPDATE.md` - 本文档

---

## 🎯 更新总结

本次更新主要解决了以下问题：

1. ✅ 将医生和管理员登录分离，提供更清晰的用户体验
2. ✅ 修正Admin模型以匹配实际数据库结构（sys_admin表）
3. ✅ 添加SysRole模型支持角色管理
4. ✅ 更新所有相关文档和测试脚本
5. ✅ 提供密码兼容性支持（明文和加密）

---

**更新完成时间：** 2026年1月21日  
**更新者：** AI Assistant (Gemini 3 Pro)  
**版本：** v1.1





