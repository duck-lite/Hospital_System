# 🔧 数据库连接错误修复指南

## ❌ 错误信息

```
(pymysql.err.OperationalError) (1045, "Access denied for user 'root'@'localhost' (using password: YES)")
```

## 🔍 问题原因

**数据库密码不正确** - `config.py` 中配置的密码与你的MySQL实际密码不匹配。

当前配置的密码是：`duck_lite`

## ✅ 解决方案

### 方案1: 修改config.py中的密码（推荐）

1. **打开配置文件**
   ```
   server/config.py
   ```

2. **找到这一行**
   ```python
   SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:duck_lite@localhost:3306/hospital_system'
   ```

3. **修改为你的MySQL密码**
   ```python
   SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'
   ```

4. **保存文件并重启后端服务**

### 方案2: 修改MySQL密码为duck_lite

如果你想使用配置文件中的密码，可以修改MySQL的root密码：

```sql
-- 登录MySQL
mysql -u root -p

-- 修改密码
ALTER USER 'root'@'localhost' IDENTIFIED BY 'duck_lite';
FLUSH PRIVILEGES;
```

## 📋 完整修复步骤

### 步骤1: 确认你的MySQL密码

如果不记得密码，可以：
1. 查看之前的配置文件
2. 或者重置MySQL密码

### 步骤2: 修改config.py

```python
# server/config.py

class Config:
    # 数据库连接配置
    # 将 'your_password' 替换为你的实际密码
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:your_password@localhost:3306/hospital_system'
    
    # 其他配置保持不变...
```

### 步骤3: 确保数据库已创建

```sql
-- 登录MySQL
mysql -u root -p

-- 创建数据库（如果还没有）
CREATE DATABASE IF NOT EXISTS hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 查看数据库
SHOW DATABASES;

-- 退出
EXIT;
```

### 步骤4: 初始化数据库表

```bash
cd server
cd ..
cd database

# 依次执行SQL文件
mysql -u root -p hospital_system < 00_base.sql
mysql -u root -p hospital_system < 01_patient.sql
mysql -u root -p hospital_system < 02_doctor.sql
mysql -u root -p hospital_system < 03_admin.sql
```

### 步骤5: 重启后端服务

```bash
cd server
python run.py
```

## ✅ 验证修复

### 1. 后端启动成功

应该看到类似输出：
```
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

### 2. 没有数据库错误

不应该再看到 `Access denied` 错误

### 3. 前端可以获取数据

刷新前端页面，应该能看到数据而不是错误提示

## 🐛 常见问题

### 问题1: 忘记MySQL密码

**解决方案**:

**Windows**:
1. 停止MySQL服务
2. 以安全模式启动MySQL
3. 重置密码

**详细步骤**:
```bash
# 停止MySQL服务
net stop mysql

# 以安全模式启动
mysqld --skip-grant-tables

# 新开一个终端，登录MySQL（无需密码）
mysql -u root

# 重置密码
USE mysql;
UPDATE user SET authentication_string=PASSWORD('new_password') WHERE User='root';
FLUSH PRIVILEGES;
EXIT;

# 重启MySQL服务
net start mysql
```

### 问题2: 数据库不存在

**错误信息**:
```
Unknown database 'hospital_system'
```

**解决方案**:
```sql
mysql -u root -p
CREATE DATABASE hospital_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### 问题3: MySQL服务未启动

**错误信息**:
```
Can't connect to MySQL server on 'localhost'
```

**解决方案**:
```bash
# Windows
net start mysql

# 或者在服务管理器中启动MySQL服务
```

### 问题4: 端口被占用

**错误信息**:
```
Port 3306 is already in use
```

**解决方案**:
```bash
# 查看占用端口的进程
netstat -ano | findstr :3306

# 结束进程
taskkill /PID <进程ID> /F
```

## 📝 配置文件示例

### 正确的配置格式

```python
# server/config.py

class Config:
    SECRET_KEY = 'xu-xinghang-team-secret-key-2026'
    
    # 数据库连接配置
    # 格式: mysql+pymysql://用户名:密码@地址:端口/数据库名
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = True
```

### 常见密码示例

```python
# 如果密码是 123456
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/hospital_system'

# 如果密码是 root
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:root@localhost:3306/hospital_system'

# 如果密码是 password
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:password@localhost:3306/hospital_system'

# 如果没有密码（不推荐）
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost:3306/hospital_system'
```

## 🔐 安全建议

1. **不要使用简单密码** - 如 123456, root 等
2. **不要将密码提交到Git** - 使用环境变量
3. **定期更换密码**
4. **限制root用户的远程访问**

### 使用环境变量（推荐）

```python
# server/config.py
import os

class Config:
    # 从环境变量读取密码
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'duck_lite'
    SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://root:{DB_PASSWORD}@localhost:3306/hospital_system'
```

然后在启动前设置环境变量：
```bash
# Windows
set DB_PASSWORD=你的密码
python run.py

# Linux/Mac
export DB_PASSWORD=你的密码
python run.py
```

## ✅ 检查清单

- [ ] MySQL服务已启动
- [ ] 数据库 hospital_system 已创建
- [ ] config.py 中的密码已修改为正确密码
- [ ] 数据库表已初始化
- [ ] 后端服务已重启
- [ ] 前端可以正常获取数据

## 📞 如果问题仍未解决

请检查：
1. MySQL版本是否 >= 5.7
2. pymysql是否已安装：`pip install pymysql`
3. 防火墙是否阻止了3306端口
4. MySQL配置文件是否正确

---

**修复优先级**: 🔴 高  
**预计修复时间**: 5分钟  
**难度**: ⭐⭐☆☆☆

