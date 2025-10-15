# 中东后端运营项目管理平台

一个基于 Vue 3 + Flask 的现代化项目管理系统，专为团队协作和任务管理而设计。

## 功能特性

### 🔐 用户认证系统
- 用户注册和登录
- JWT Token 认证
- 角色权限管理（团队领导/团队成员）

### 📊 仪表盘
- 项目和任务统计概览
- 团队成员管理
- 快速操作入口

### 📁 项目管理
- 文件夹分类管理
- 项目创建和编辑
- 项目进度跟踪
- 任务分配和管理

### 📋 看板视图
- 按人员组织的任务看板
- 拖拽式任务状态更新
- 直观的任务进度展示

### 📈 时间轴视图
- 项目时间线展示
- 任务进度可视化

## 技术栈

### 前端
- **Vue 3** - 渐进式 JavaScript 框架
- **Vite** - 快速构建工具
- **Axios** - HTTP 客户端
- **Chart.js** - 图表库

### 后端
- **Flask** - Python Web 框架
- **SQLAlchemy** - ORM 数据库工具
- **Flask-JWT-Extended** - JWT 认证
- **SQLite** - 轻量级数据库

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 安装依赖：
```bash
pip install -r requirements.txt
```

3. 启动后端服务：
```bash
python app.py
```

后端服务将在 `http://localhost:5001` 启动

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

前端服务将在 `http://localhost:3000` 启动

## 使用说明

### 初始设置
1. 首次运行时，系统会自动创建数据库表
2. 注册第一个用户账号
3. 登录系统开始使用

### 主要功能

#### 团队管理
- 团队领导可以添加和管理团队成员
- 支持角色权限控制

#### 项目管理
- 创建文件夹来组织项目
- 为项目分配负责人和设置优先级
- 跟踪项目进度和状态

#### 任务管理
- 在项目下创建具体任务
- 分配任务给团队成员
- 更新任务状态和优先级

#### 看板视图
- 按人员查看任务分布
- 快速更新任务状态
- 直观的工作负载展示

## 项目结构

```
项目管理 copy/
├── backend/                 # 后端代码
│   ├── app.py              # Flask 应用主文件
│   ├── requirements.txt    # Python 依赖
│   └── instance/           # 数据库文件目录
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── components/     # Vue 组件
│   │   ├── App.vue        # 主应用组件
│   │   └── main.js        # 应用入口
│   ├── package.json       # Node.js 依赖
│   └── vite.config.js     # Vite 配置
└── README.md              # 项目说明
```

## API 接口

### 认证接口
- `POST /api/register` - 用户注册
- `POST /api/login` - 用户登录
- `GET /api/user/profile` - 获取用户信息

### 用户管理
- `GET /api/users` - 获取用户列表
- `POST /api/users` - 创建用户
- `DELETE /api/users/{id}` - 删除用户

### 项目管理
- `GET /api/folders` - 获取文件夹列表
- `POST /api/folders` - 创建文件夹
- `GET /api/projects` - 获取项目列表
- `POST /api/projects` - 创建项目

### 任务管理
- `GET /api/tasks` - 获取任务列表
- `POST /api/tasks` - 创建任务
- `PUT /api/tasks/{id}` - 更新任务
- `DELETE /api/tasks/{id}` - 删除任务

### 统计数据
- `GET /api/stats` - 获取统计数据
- `GET /api/timeline/projects` - 获取项目时间轴
- `GET /api/timeline/tasks` - 获取任务时间轴

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 联系方式

如有问题或建议，请通过以下方式联系：
- GitHub Issues: [https://github.com/canu0316/-/issues](https://github.com/canu0316/-/issues)

---

**注意**: 这是一个演示项目，请根据实际需求进行安全配置和部署优化。