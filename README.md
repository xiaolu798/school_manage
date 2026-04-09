📘 校园资源共享平台（School Manage）
📌 项目简介

校园资源共享平台（School Manage）是一个基于 Django + Vue3 + 深度学习图像识别 的智能资源管理系统。

系统面向校园场景，提供资源发布、借用管理及智能分类等功能。用户可通过上传资源图片，系统自动识别资源类别（如书籍、电子设备、公共资源），从而提升资源管理效率与用户体验。

🚀 项目亮点
🤖 基于 ResNet50 的图像自动分类
🔐 JWT 身份认证机制（无状态登录）
🧩 前后端分离架构（Vue3 + Django）
📦 RESTful API 设计
📷 图片上传 + 自动识别分类
📊 资源借用与管理系统
🛠 技术栈
🔧 后端
Python
Django
Django REST Framework（DRF）
JWT（djangorestframework-simplejwt）
🎨 前端
Vue3
Vue Router
Axios
Element Plus
🤖 AI 模块
TensorFlow
Keras
ResNet50（迁移学习）
🗄 数据库
MySQL
📁 项目结构
SchoolManage/
│
├── backend/                # Django 后端
│   ├── api/
│   ├── models/
│   ├── views/
│   ├── serializers/
│   └── settings.py
│
├── frontend/               # Vue 前端
│   ├── src/
│   ├── components/
│   └── views/
│
├── ai_model/               # 深度学习模块
│   ├── train.py
│   ├── predict.py
│   └── dataset/
│
├── media/                  # 上传文件
├── requirements.txt
└── README.md
⚙️ 功能模块
👤 用户模块
用户注册 / 登录
JWT 身份认证
权限控制
📦 资源模块
资源发布
图片上传
自动分类
资源展示
🤖 AI识别模块
图片输入
模型预测
分类结果返回
📚 借用模块
资源借用
借用记录管理
🧠 AI模型说明

本系统采用 ResNet50 进行图像分类，基于迁移学习实现：

使用 ImageNet 预训练权重
支持三类资源识别：
📕 书籍
💻 电子设备
🏫 公共资源

通过对上传图片进行分析，实现资源的自动分类与管理。

🗄 数据库设计

系统基于 MySQL 构建，结合 Django ORM 实现数据操作。

主要数据表包括：

用户表（User）
资源表（Resource）
分类表（Category）
借用记录表（Borrow）
📌 特点
支持高并发访问
数据结构清晰
易于扩展与维护
ORM 提供良好的解耦能力
📦 安装与运行
1️⃣ 克隆项目
git clone https://github.com/xiaolu798/school_manage.git


# 数据库迁移
python manage.py migrate

# 启动服务
python manage.py runserver
3️⃣ 前端启动（Vue）
cd vue-schoolResource
npm install
npm run dev
