# 🏥 医院挂号与病历管理系统 - Admin模块

## 📋 项目概述

本项目是医院挂号与病历管理系统的**管理员模块**，提供完整的挂号管理、候诊与分诊管理、排班管理等功能。

**开发者**: 洪澍雨 (Hong Shuyu)  
**完成日期**: 2026-01-20  
**状态**: ✅ 100% 完成

---

## ✨ 功能特性

### 📊 数据总览 (Dashboard)
- 今日挂号数、候诊人数、已完成数、在岗医生数统计
- 候诊室实时状态监控
- 今日排班概览

### 📝 挂号管理 (Registration)
- 挂号列表查询（支持搜索、分页）
- 新增挂号（自动生成排队号、扣减号源）
- 修改挂号信息
- 退号处理（自动恢复号源）

### ⏰ 候诊与分诊 (Waiting)
- 候诊队列实时显示
- 呼叫患者功能
- 过号处理
- 确认进入诊室
- 统计信息（候诊人数、平均等待时间、完成数、过号数）

### 📅 排班管理 (Schedule)
- 排班列表查询（支持搜索、分页）
- 新增排班（检查重复排班）
- 修改排班信息
- 切换状态（正常/停诊）
- 删除排班（检查约束）

---

## 🚀 快速启动

### 1. 启动后端服务

```bash
cd server
python run.py
```

后端将在 `http://localhost:5000` 启动

### 2. 启动前端服务

```bash
cd client
npm install  # 首次运行
npm run dev
```

前端将在 `http://localhost:5173` 启动

### 3. 访问系统

```
http://localhost:5173/admin/dashboard      # 数据总览
http://localhost:5173/admin/registration   # 挂号管理
http://localhost:5173/admin/waiting        # 候诊与分诊
http://localhost:5173/admin/schedule       # 排班管理
```

---

## 📊 技术栈

### 后端
- **框架**: Flask 2.x
- **ORM**: SQLAlchemy
- **数据库**: MySQL 8.0
- **跨域**: Flask-CORS

### 前端
- **框架**: Vue 3 (Composition API)
- **UI库**: Element Plus
- **HTTP客户端**: Axios
- **路由**: Vue Router
- **构建工具**: Vite

---

## 📁 项目结构

```
Hospital_System-dev/
├── server/                          # 后端
│   ├── app/
│   │   ├── blueprints/
│   │   │   └── admin.py            # 25个API接口
│   │   ├── models/
│   │   │   └── admin.py            # 数据模型
│   │   └── __init__.py             # 应用初始化
│   └── test_admin_api.py           # API测试脚本
├── client/                          # 前端
│   └── src/
│       ├── api/
│       │   ├── request.js          # Axios配置
│       │   └── admin.js            # API接口函数
│       └── views/
│           └── Admin/
│               ├── Dashboard.vue    # 数据总览
│               ├── Registration.vue # 挂号管理
│               ├── Waiting.vue      # 候诊与分诊
│               └── Schedule.vue     # 排班管理
└── database/                        # 数据库脚本
    └── 03_admin.sql                # 管理模块表结构
```

---

## 📚 文档导航

### 核心文档
- **[API文档](server/app/blueprints/ADMIN_API.md)** - 完整的API接口说明
- **[前端集成指南](client/src/views/Admin/API_INTEGRATION.md)** - 前端如何调用API
- **[快速启动指南](ADMIN_QUICKSTART.md)** - 5分钟快速上手

### 详细文档
- **[完整实现文档](server/app/blueprints/ADMIN_README.md)** - 详细的技术实现说明
- **[前后端连接报告](ADMIN_FRONTEND_BACKEND_CONNECTION.md)** - 前后端对接详情
- **[项目总结](ADMIN_SUMMARY.md)** - 开发总结和统计
- **[最终报告](ADMIN_FINAL_REPORT.md)** - 完整的项目报告
- **[完成检查清单](ADMIN_CHECKLIST.md)** - 详细的完成检查

---

## 🎯 核心功能

### 25个API接口

| 模块 | 接口数量 | 说明 |
|------|---------|------|
| Dashboard | 3 | 数据总览统计 |
| Registration | 4 | 挂号CRUD操作 |
| Waiting & Triage | 5 | 候诊分诊管理 |
| Schedule | 5 | 排班CRUD操作 |
| 辅助数据 | 8 | 下拉选项数据 |

### 4个前端页面

所有页面已完全连接后端API，实现真实数据交互。

---

## 🔧 技术亮点

### 1. 并发控制
使用数据库行锁防止号源超卖：
```python
schedule = Schedule.query.filter_by(
    schedule_id=schedule_id
).with_for_update().first()
```

### 2. 自动生成排队号
每个候诊室每天从 A001 开始自动编号

### 3. 复杂联表查询
支持多表联查，提供完整的业务数据

### 4. 统一错误处理
前后端统一的错误处理机制，用户体验友好

---

## 🧪 测试

### 运行API测试

```bash
cd server
python test_admin_api.py
```

测试脚本会自动测试所有25个API接口。

---

## 📊 代码统计

- **后端代码**: 1368行
- **前端代码**: 590行
- **技术文档**: 2891行
- **总计**: 4849行

---

## ✅ 完成状态

- ✅ 后端API: 25个接口全部实现
- ✅ 前端页面: 4个页面全部连接
- ✅ 技术文档: 7份文档完整详尽
- ✅ 测试脚本: 自动化测试可用
- ✅ 代码质量: 达到生产标准

---

## 🔐 安全特性

- ✅ SQL注入防护
- ✅ 并发控制机制
- ✅ 参数验证完整
- ✅ CORS跨域配置
- ✅ 错误信息安全

---

## 📝 使用说明

### 前置条件

1. **数据库**: MySQL 8.0+
2. **Python**: 3.8+
3. **Node.js**: 16+

### 配置数据库

编辑 `server/config.py`：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:你的密码@localhost:3306/hospital_system'
```

### 初始化数据库

```bash
mysql -u root -p < database/00_base.sql
mysql -u root -p < database/01_patient.sql
mysql -u root -p < database/02_doctor.sql
mysql -u root -p < database/03_admin.sql
```

---

## 🐛 常见问题

### 1. 端口被占用

```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <进程ID> /F
```

### 2. 数据库连接失败

检查 `server/config.py` 中的数据库配置是否正确。

### 3. CORS跨域错误

确保后端已启用CORS：
```python
from flask_cors import CORS
CORS(app)
```

---

## 📞 联系方式

如有问题或建议，请联系开发者：洪澍雨 (Hong Shuyu)

---

## 📄 许可证

本项目仅用于学习和研究目的。

---

**版本**: v1.0  
**最后更新**: 2026-01-20  
**状态**: ✅ 已完成并测试

