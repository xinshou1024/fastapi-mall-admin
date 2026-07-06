# FastAPI 商城后台项目计划执行书（同步数据库版本）

## 1. 项目定位

本项目定位为：

> 基于 FastAPI + SQLAlchemy 同步 ORM 的商城后台管理系统 / 订单库存业务系统。

由于该系统主要面向后台管理人员使用，不直接承接大量用户端高并发流量，因此数据库层采用 **同步 SQLAlchemy Session** 更合适：

- 代码结构更简单
- 调试成本更低
- 与 Alembic、事务管理、后台业务逻辑结合更直观
- 更适合后台管理系统、ERP、订单管理系统、中小型业务后台
- 后期如有高并发 API，可单独拆出异步服务或优化局部接口

---

## 2. 最终技术栈

```text
后端框架：FastAPI
ORM：SQLAlchemy 2.x 同步模式
数据库迁移：Alembic
数据库：PostgreSQL，开发阶段也可使用 MySQL
数据库驱动：psycopg2 / psycopg
缓存：Redis
认证：JWT
参数校验：Pydantic v2
配置管理：pydantic-settings
密码加密：passlib / bcrypt
日志：logging / loguru
文件上传：Local / MinIO / S3 可扩展
部署：Docker + Docker Compose
反向代理：Nginx
接口文档：OpenAPI / Swagger
测试：pytest
```

---

## 3. 总体架构

```text
管理后台前端
    ↓
Nginx
    ↓
FastAPI Backend
    ↓
业务模块层
    ↓
SQLAlchemy 同步 Session
    ↓
PostgreSQL / Redis / 文件存储
```

后端内部采用分层架构：

```text
Router 路由层
    ↓
Schema 参数校验层
    ↓
Service 业务逻辑层
    ↓
CRUD / Repository 数据访问层
    ↓
Model 数据模型层
    ↓
Database / Redis / Storage
```

每个业务模块保持统一结构：

```text
module_name/
├── router.py        # API 路由
├── schema.py        # Pydantic 入参和出参
├── model.py         # SQLAlchemy 模型
├── service.py       # 业务逻辑
├── crud.py          # 数据访问
├── constants.py     # 常量
└── permissions.py   # 权限码，可选
```

---

## 4. 推荐最终目录结构

```text
fastapi-mall-admin/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── api/
│   │   │   ├── deps.py
│   │   │   └── v1/
│   │   │       └── router.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── redis.py
│   │   │   ├── logging.py
│   │   │   ├── exceptions.py
│   │   │   └── exception_handlers.py
│   │   │
│   │   ├── common/
│   │   │   ├── response.py
│   │   │   ├── error_codes.py
│   │   │   └── pagination.py
│   │   │
│   │   ├── db/
│   │   │   ├── session.py
│   │   │   ├── base.py
│   │   │   ├── mixins.py
│   │   │   └── init_db.py
│   │   │
│   │   ├── middlewares/
│   │   │   ├── trace.py
│   │   │   └── request_log.py
│   │   │
│   │   ├── modules/
│   │   │   ├── auth/
│   │   │   ├── user/
│   │   │   ├── role/
│   │   │   ├── permission/
│   │   │   ├── menu/
│   │   │   ├── file/
│   │   │   ├── category/
│   │   │   ├── brand/
│   │   │   ├── product/
│   │   │   ├── inventory/
│   │   │   ├── order/
│   │   │   ├── aftersale/
│   │   │   ├── dashboard/
│   │   │   └── audit/
│   │   │
│   │   └── utils/
│   │       ├── cache.py
│   │       ├── lock.py
│   │       ├── audit.py
│   │       └── datetime.py
│   │
│   ├── alembic/
│   ├── tests/
│   ├── requirements.txt
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── Dockerfile
│   └── .env.example
│
├── deploy/
│   └── nginx/
│       └── default.conf
│
├── docs/
│   ├── deploy.md
│   ├── api.md
│   └── database.md
│
├── scripts/
├── docker-compose.yml
├── README.md
└── .gitignore
```

---

## 5. 环境变量设计

### 5.1 `.env.example`

```env
APP_NAME=FastAPI Mall Admin
APP_ENV=development
APP_DEBUG=true
APP_VERSION=1.0.0

HOST=0.0.0.0
PORT=8000
API_PREFIX=/api/v1
TIMEZONE=Asia/Shanghai

SECRET_KEY=please-change-this-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=120
REFRESH_TOKEN_EXPIRE_DAYS=7

DB_HOST=db
DB_PORT=5432
DB_NAME=mall_admin
DB_USER=postgres
DB_PASSWORD=postgres
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/mall_admin
DB_ECHO=false
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=
REDIS_URL=redis://redis:6379/0

BACKEND_CORS_ORIGINS=http://localhost:5173,http://localhost:3000

UPLOAD_STORAGE=local
UPLOAD_DIR=uploads
MAX_UPLOAD_SIZE=10485760
MEDIA_URL=/media

LOG_LEVEL=INFO
LOG_DIR=logs

FIRST_SUPERUSER_USERNAME=admin
FIRST_SUPERUSER_PASSWORD=admin123456
FIRST_SUPERUSER_EMAIL=admin@example.com
```

### 5.2 同步数据库连接 URL

PostgreSQL 推荐：

```env
DATABASE_URL=postgresql+psycopg2://postgres:postgres@db:5432/mall_admin
```

或者使用新版 psycopg：

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@db:5432/mall_admin
```

MySQL 可选：

```env
DATABASE_URL=mysql+pymysql://root:password@db:3306/mall_admin
```

---

## 6. 同步 SQLAlchemy 数据库设计

### 6.1 数据库连接模块

文件：

```text
backend/app/db/session.py
```

职责：

```text
创建同步 engine
创建 SessionLocal
提供 get_db Depends
统一管理数据库 Session 生命周期
```

示例：

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 6.2 接口中使用同步 Session

```python
from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    return user_service.list_users(db)
```

### 6.3 Service 层使用同步事务

```python
def create_user(db: Session, data: UserCreate):
    user = User(**data.model_dump())
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

### 6.4 复杂业务建议使用显式事务

例如创建订单：

```python
def create_order(db: Session, data: OrderCreate, current_user: User):
    try:
        # 1. 校验 SKU
        # 2. 校验库存
        # 3. 锁定库存
        # 4. 创建订单
        # 5. 创建订单明细
        # 6. 写订单日志
        db.commit()
    except Exception:
        db.rollback()
        raise
```

---

## 7. 执行阶段总览

```text
阶段 0：项目准备
阶段 1：基础工程搭建
阶段 2：环境变量与配置管理
阶段 3：同步数据库与 Alembic
阶段 4：统一响应、异常处理、错误码
阶段 5：日志系统与中间件
阶段 6：Redis 连接与缓存工具
阶段 7：认证登录与 JWT
阶段 8：RBAC 权限系统
阶段 9：系统管理模块
阶段 10：文件上传与图片管理
阶段 11：商品中心
阶段 12：库存中心
阶段 13：订单中心
阶段 14：售后中心
阶段 15：数据看板
阶段 16：操作日志 / 系统审计
阶段 17：Docker 部署
阶段 18：Nginx 反向代理
阶段 19：接口测试
阶段 20：文档整理
阶段 21：生产安全与优化
阶段 22：最终交付
```

---

# 阶段 0：项目准备

## 0.1 明确项目范围

### 任务

确定本项目第一版要完成的核心能力。

### 第一版核心范围

```text
基础框架
同步数据库连接
Alembic 迁移
Redis 连接
统一响应
全局异常
JWT 登录
RBAC 权限
用户管理
角色管理
权限管理
文件上传
商品管理
库存管理
订单管理
操作日志
Docker 部署
Nginx 反向代理
```

### 后置功能

```text
复杂售后流程
真实支付接入
复杂数据看板
分仓库存
消息队列
定时任务
多租户
对象存储
```

### 产出

```text
项目范围说明
MVP 功能清单
```

### 验收标准

```text
明确第一版做什么
明确哪些功能后置
```

---

## 0.2 初始化 Git 仓库

### 任务

创建项目仓库。

```bash
mkdir fastapi-mall-admin
cd fastapi-mall-admin
git init
```

### 产出

```text
Git 仓库
README.md
.gitignore
```

### 验收标准

```text
项目可以被 Git 管理
敏感配置不会提交
```

---

## 0.3 编写 .gitignore

```gitignore
__pycache__/
*.pyc
.venv/
venv/

.env
.env.*
!.env.example

logs/
uploads/
media/

.pytest_cache/
.mypy_cache/
.ruff_cache/

.idea/
.vscode/

*.sqlite3
```

---

# 阶段 1：基础工程搭建

## 1.1 创建后端目录

```text
backend/
├── app/
│   ├── main.py
│   ├── core/
│   ├── db/
│   ├── api/
│   ├── common/
│   ├── modules/
│   ├── middlewares/
│   └── utils/
├── tests/
├── requirements.txt
├── pyproject.toml
├── Dockerfile
└── .env.example
```

### 验收标准

```text
目录结构清晰
可以开始写 FastAPI 应用
```

---

## 1.2 创建 FastAPI 入口

文件：

```text
backend/app/main.py
```

```python
from fastapi import FastAPI

app = FastAPI(
    title="FastAPI Mall Admin",
    version="1.0.0",
    description="FastAPI 商城后台管理系统",
)


@app.get("/health")
def health_check():
    return {"status": "ok"}
```

### 验收标准

启动后访问：

```text
GET /health
```

返回：

```json
{"status": "ok"}
```

---

## 1.3 安装基础依赖

`requirements.txt`：

```txt
fastapi
uvicorn[standard]
pydantic
pydantic-settings

sqlalchemy
psycopg2-binary
alembic

redis

python-jose[cryptography]
passlib[bcrypt]
python-multipart

pytest
httpx
```

### 启动命令

```bash
cd backend
uvicorn app.main:app --reload
```

### 验收标准

```text
项目可以正常启动
Swagger 文档可以访问
```

---

## 1.4 配置 pyproject.toml

建议加入：

```text
ruff
black
pytest
```

### 验收标准

```text
代码风格统一
测试命令可执行
```

---

# 阶段 2：环境变量与配置管理

## 2.1 创建 `.env.example`

使用本文第 5 节中的 `.env.example`。

### 验收标准

```text
不包含真实生产密钥
开发者可以复制为 .env 使用
```

---

## 2.2 创建配置模块

文件：

```text
backend/app/core/config.py
```

职责：

```text
读取环境变量
提供 settings 单例
区分开发、测试、生产环境
```

建议字段：

```text
APP_NAME
APP_ENV
APP_DEBUG
APP_VERSION
API_PREFIX
SECRET_KEY
JWT_ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES
DATABASE_URL
DB_ECHO
DB_POOL_SIZE
DB_MAX_OVERFLOW
REDIS_URL
BACKEND_CORS_ORIGINS
UPLOAD_DIR
LOG_LEVEL
FIRST_SUPERUSER_USERNAME
FIRST_SUPERUSER_PASSWORD
```

### 验收标准

```python
from app.core.config import settings
print(settings.APP_NAME)
```

可以正确读取配置。

---

# 阶段 3：同步数据库与 Alembic

## 3.1 创建同步数据库连接

文件：

```text
backend/app/db/session.py
```

任务：

```text
create_engine
SessionLocal
get_db
连接池配置
```

### 验收标准

```text
接口中可以通过 Depends(get_db) 获取同步 Session
```

---

## 3.2 创建 Base Model

文件：

```text
backend/app/db/base.py
```

任务：

```text
定义 DeclarativeBase
统一导入所有业务模型
供 Alembic 自动识别
```

### 验收标准

```text
所有模型都继承统一 Base
Alembic 可以读取 metadata
```

---

## 3.3 创建通用 Mixin

文件：

```text
backend/app/db/mixins.py
```

建议：

```text
IDMixin
TimestampMixin
SoftDeleteMixin
```

字段：

```text
id
created_at
updated_at
deleted_at
is_deleted
```

### 验收标准

```text
业务表不重复写公共字段
```

---

## 3.4 初始化 Alembic

命令：

```bash
cd backend
alembic init alembic
```

需要修改：

```text
alembic.ini
alembic/env.py
```

注意：

```text
同步 SQLAlchemy 不需要 async_engine_from_config
使用 engine_from_config 或直接读取 settings.DATABASE_URL
```

### 验收标准

```bash
alembic revision --autogenerate -m "init"
alembic upgrade head
```

可以正常执行。

---

## 3.5 创建第一个测试模型

建议先创建 User 模型或 Demo 模型，验证迁移链路。

### 验收标准

```text
生成迁移文件
数据库创建对应表
```

---

# 阶段 4：统一响应、异常处理、错误码

## 4.1 统一响应格式

文件：

```text
backend/app/common/response.py
```

格式：

```json
{
  "code": 0,
  "message": "success",
  "data": {},
  "trace_id": null
}
```

方法：

```text
success()
fail()
page_response()
```

### 验收标准

```text
普通接口、分页接口、异常接口返回结构统一
```

---

## 4.2 分页响应

文件：

```text
backend/app/common/pagination.py
```

格式：

```json
{
  "items": [],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

### 验收标准

```text
所有列表接口使用统一分页结构
```

---

## 4.3 业务异常类

文件：

```text
backend/app/core/exceptions.py
```

异常类型：

```text
BusinessException
UnauthorizedException
ForbiddenException
NotFoundException
ValidationException
```

### 验收标准

```python
raise BusinessException(code=40001, message="用户名或密码错误")
```

可以被统一处理。

---

## 4.4 全局异常处理器

文件：

```text
backend/app/core/exception_handlers.py
```

处理：

```text
业务异常
请求参数异常
认证异常
权限异常
数据库异常
未知异常
```

### 验收标准

```text
所有异常返回统一响应格式
```

---

## 4.5 错误码设计

文件：

```text
backend/app/common/error_codes.py
```

建议：

```text
0       成功
40000   请求参数错误
40001   用户名或密码错误
40100   未登录或 token 无效
40300   无权限
40400   资源不存在
40900   数据冲突
50000   系统异常
```

---

# 阶段 5：日志系统与中间件

## 5.1 日志配置

文件：

```text
backend/app/core/logging.py
```

记录：

```text
应用日志
错误日志
请求日志
业务日志
```

### 验收标准

```text
控制台和日志文件可以输出标准日志
```

---

## 5.2 Trace ID 中间件

文件：

```text
backend/app/middlewares/trace.py
```

作用：

```text
每个请求生成唯一 trace_id
响应中返回 trace_id
日志中记录 trace_id
```

### 验收标准

```text
请求日志和响应中可以看到 trace_id
```

---

## 5.3 请求日志中间件

文件：

```text
backend/app/middlewares/request_log.py
```

记录：

```text
method
path
ip
user_agent
status_code
cost_time
trace_id
```

### 验收标准

```text
每个请求都有访问日志
```

---

## 5.4 CORS 配置

文件：

```text
backend/app/main.py
```

根据：

```text
BACKEND_CORS_ORIGINS
```

设置允许来源。

### 验收标准

```text
前端本地开发环境可以正常调用后端接口
```

---

# 阶段 6：Redis 连接与缓存工具

## 6.1 Redis 客户端

文件：

```text
backend/app/core/redis.py
```

职责：

```text
创建 Redis 客户端
应用启动时连接
应用关闭时释放
提供 get_redis
```

### 验收标准

```text
应用可以成功连接 Redis
```

---

## 6.2 缓存工具

文件：

```text
backend/app/utils/cache.py
```

方法：

```text
get_cache
set_cache
delete_cache
exists_cache
```

### 验收标准

```text
业务代码可以简单读写缓存
```

---

## 6.3 Redis 锁工具

文件：

```text
backend/app/utils/lock.py
```

用途：

```text
库存扣减
防止重复处理订单
防止并发调整库存
```

### 验收标准

```text
后续库存模块可以复用 Redis 锁
```

---

# 阶段 7：认证登录与 JWT

## 7.1 用户模型

模块：

```text
app/modules/user/
```

文件：

```text
model.py
schema.py
crud.py
service.py
router.py
```

表：

```text
users
```

字段：

```text
id
username
password_hash
nickname
email
phone
avatar
status
is_superuser
last_login_at
created_at
updated_at
```

### 验收标准

```text
users 表迁移成功
```

---

## 7.2 密码加密工具

文件：

```text
backend/app/core/security.py
```

方法：

```text
get_password_hash
verify_password
```

### 验收标准

```text
数据库不保存明文密码
```

---

## 7.3 JWT 工具

文件：

```text
backend/app/core/security.py
```

方法：

```text
create_access_token
create_refresh_token
decode_token
```

Token 内容：

```json
{
  "sub": "user_id",
  "username": "admin",
  "roles": ["admin"],
  "exp": "过期时间"
}
```

### 验收标准

```text
登录成功可以生成 token
token 可以被解析
```

---

## 7.4 Auth 模块

模块：

```text
app/modules/auth/
```

接口：

```text
POST /api/v1/auth/login
POST /api/v1/auth/logout
POST /api/v1/auth/refresh
GET  /api/v1/auth/me
```

### 验收标准

```text
用户可以登录
可以获取当前登录用户
```

---

## 7.5 当前用户依赖

文件：

```text
backend/app/api/deps.py
```

实现：

```text
get_current_user
get_current_active_user
require_login
```

### 验收标准

```text
未登录访问受保护接口返回 401
```

---

## 7.6 初始化管理员

文件：

```text
backend/app/db/init_db.py
```

环境变量：

```text
FIRST_SUPERUSER_USERNAME
FIRST_SUPERUSER_PASSWORD
FIRST_SUPERUSER_EMAIL
```

### 验收标准

```text
首次初始化后存在 admin 用户
admin 可以登录
```

---

# 阶段 8：RBAC 权限系统

## 8.1 角色模型

表：

```text
roles
```

字段：

```text
id
name
code
description
status
created_at
updated_at
```

### 验收标准

```text
可以创建角色
```

---

## 8.2 权限模型

表：

```text
permissions
```

字段：

```text
id
name
code
module
description
created_at
updated_at
```

权限码示例：

```text
user:view
user:create
user:update
user:delete

role:view
role:create
role:update
role:delete

product:view
product:create
product:update
product:delete

inventory:view
inventory:adjust
inventory:lock
inventory:release

order:view
order:ship
order:cancel
order:refund
```

### 验收标准

```text
可以维护权限点
```

---

## 8.3 用户角色关联

表：

```text
user_roles
```

字段：

```text
user_id
role_id
```

### 验收标准

```text
一个用户可以绑定多个角色
```

---

## 8.4 角色权限关联

表：

```text
role_permissions
```

字段：

```text
role_id
permission_id
```

### 验收标准

```text
一个角色可以绑定多个权限
```

---

## 8.5 权限 Depends

文件：

```text
backend/app/api/deps.py
```

实现：

```text
require_role(role_code)
require_permission(permission_code)
```

使用：

```python
@router.post("/products")
def create_product(
    current_user=Depends(require_permission("product:create")),
):
    pass
```

### 验收标准

```text
没有权限访问接口返回 403
```

---

## 8.6 权限缓存

Redis Key：

```text
user:permissions:{user_id}
```

场景：

```text
登录后缓存权限
权限变更后清除缓存
接口鉴权时优先读取缓存
```

### 验收标准

```text
权限校验不会每次都查询多张关系表
```

---

# 阶段 9：系统管理模块

## 9.1 用户管理

接口：

```text
GET    /api/v1/users
POST   /api/v1/users
GET    /api/v1/users/{id}
PUT    /api/v1/users/{id}
DELETE /api/v1/users/{id}
PUT    /api/v1/users/{id}/disable
PUT    /api/v1/users/{id}/enable
PUT    /api/v1/users/{id}/reset-password
POST   /api/v1/users/{id}/roles
```

功能：

```text
用户列表
用户详情
创建用户
编辑用户
禁用用户
启用用户
重置密码
分配角色
```

---

## 9.2 角色管理

接口：

```text
GET    /api/v1/roles
POST   /api/v1/roles
GET    /api/v1/roles/{id}
PUT    /api/v1/roles/{id}
DELETE /api/v1/roles/{id}
POST   /api/v1/roles/{id}/permissions
```

---

## 9.3 权限管理

接口：

```text
GET    /api/v1/permissions
POST   /api/v1/permissions
PUT    /api/v1/permissions/{id}
DELETE /api/v1/permissions/{id}
```

---

## 9.4 菜单管理

表：

```text
menus
role_menus
```

接口：

```text
GET    /api/v1/menus
GET    /api/v1/menus/tree
POST   /api/v1/menus
PUT    /api/v1/menus/{id}
DELETE /api/v1/menus/{id}
```

功能：

```text
菜单树
按钮权限
路由权限
角色菜单分配
```

---

# 阶段 10：文件上传与图片管理

## 10.1 文件模型

表：

```text
files
```

字段：

```text
id
file_name
original_name
file_url
file_path
file_size
mime_type
storage_type
business_type
business_id
created_by
created_at
```

---

## 10.2 本地上传接口

接口：

```text
POST /api/v1/files/upload
```

逻辑：

```text
校验文件大小
校验文件类型
生成唯一文件名
保存到 uploads 目录
写入 files 表
返回访问 URL
```

---

## 10.3 文件管理接口

```text
GET    /api/v1/files
GET    /api/v1/files/{id}
DELETE /api/v1/files/{id}
```

---

## 10.4 预留对象存储

设计：

```text
StorageBase
LocalStorage
MinioStorage
S3Storage
OSSStorage
```

---

# 阶段 11：商品中心

## 11.1 商品分类

表：

```text
product_categories
```

接口：

```text
GET    /api/v1/categories
GET    /api/v1/categories/tree
POST   /api/v1/categories
PUT    /api/v1/categories/{id}
DELETE /api/v1/categories/{id}
```

---

## 11.2 品牌管理

表：

```text
product_brands
```

接口：

```text
GET    /api/v1/brands
POST   /api/v1/brands
PUT    /api/v1/brands/{id}
DELETE /api/v1/brands/{id}
```

---

## 11.3 商品 SPU

表：

```text
products
```

字段：

```text
id
name
subtitle
category_id
brand_id
main_image
description
status
created_at
updated_at
```

接口：

```text
GET    /api/v1/products
POST   /api/v1/products
GET    /api/v1/products/{id}
PUT    /api/v1/products/{id}
DELETE /api/v1/products/{id}
PUT    /api/v1/products/{id}/on-sale
PUT    /api/v1/products/{id}/off-sale
```

---

## 11.4 商品 SKU

表：

```text
product_skus
```

字段：

```text
id
product_id
sku_code
sku_name
price
market_price
attributes
status
created_at
updated_at
```

接口：

```text
GET    /api/v1/products/{product_id}/skus
POST   /api/v1/products/{product_id}/skus
PUT    /api/v1/skus/{id}
DELETE /api/v1/skus/{id}
```

---

## 11.5 商品图片

表：

```text
product_images
```

接口：

```text
POST   /api/v1/products/{product_id}/images
GET    /api/v1/products/{product_id}/images
DELETE /api/v1/product-images/{id}
```

---

# 阶段 12：库存中心

## 12.1 库存模型

表：

```text
stocks
```

字段：

```text
id
sku_id
total_stock
available_stock
locked_stock
sold_stock
warning_stock
created_at
updated_at
```

推荐规则：

```text
创建库存时：
available_stock = total_stock
locked_stock = 0
sold_stock = 0

下单锁库存：
available_stock -= quantity
locked_stock += quantity

支付扣库存：
locked_stock -= quantity
sold_stock += quantity

取消订单释放库存：
locked_stock -= quantity
available_stock += quantity
```

---

## 12.2 库存流水

表：

```text
stock_logs
```

字段：

```text
id
sku_id
change_type
change_quantity
before_quantity
after_quantity
business_type
business_id
remark
created_by
created_at
```

change_type：

```text
increase
decrease
lock
release
deduct
rollback
```

---

## 12.3 库存初始化

接口：

```text
POST /api/v1/stocks/init
```

---

## 12.4 库存调整

接口：

```text
POST /api/v1/stocks/adjust
```

---

## 12.5 库存锁定

接口：

```text
POST /api/v1/stocks/lock
```

---

## 12.6 库存释放

接口：

```text
POST /api/v1/stocks/release
```

---

## 12.7 库存扣减

场景：

```text
订单支付成功
```

不一定单独暴露外部接口，可以作为订单支付流程内部 Service。

---

# 阶段 13：订单中心

## 13.1 订单模型

表：

```text
orders
```

字段：

```text
id
order_no
user_id
total_amount
pay_amount
order_status
pay_status
refund_status
receiver_name
receiver_phone
receiver_address
created_at
paid_at
shipped_at
completed_at
canceled_at
```

订单状态：

```text
pending_payment
paid
pending_shipment
shipped
completed
canceled
closed
```

支付状态：

```text
unpaid
paid
refunded
partial_refunded
```

---

## 13.2 订单明细

表：

```text
order_items
```

字段：

```text
id
order_id
sku_id
product_name
sku_name
price
quantity
total_amount
created_at
```

---

## 13.3 订单日志

表：

```text
order_logs
```

字段：

```text
id
order_id
operator_id
action
from_status
to_status
remark
created_at
```

---

## 13.4 创建订单

接口：

```text
POST /api/v1/orders
```

流程：

```text
1. 接收 sku_id 和 quantity
2. 查询 SKU
3. 校验商品是否上架
4. 校验 SKU 是否可用
5. 查询库存
6. 校验库存是否充足
7. 锁定库存
8. 计算订单金额
9. 创建订单
10. 创建订单明细
11. 写入订单日志
12. 提交事务
13. 返回订单信息
```

事务要求：

```text
锁库存、创建订单、创建订单明细、写订单日志必须在同一个事务中
任意一步失败都要 rollback
```

---

## 13.5 订单列表

接口：

```text
GET /api/v1/orders
```

查询条件：

```text
订单号
用户 ID
订单状态
支付状态
创建时间
收货人手机号
```

---

## 13.6 订单详情

接口：

```text
GET /api/v1/orders/{id}
```

返回：

```text
订单主信息
订单明细
订单日志
支付信息
售后信息
```

---

## 13.7 模拟支付

接口：

```text
POST /api/v1/orders/{id}/pay
```

流程：

```text
1. 校验订单存在
2. 校验订单状态为 pending_payment
3. 校验支付状态为 unpaid
4. 扣减锁定库存
5. 更新订单状态为 pending_shipment
6. 更新支付状态为 paid
7. 记录 paid_at
8. 写入订单日志
9. 提交事务
```

---

## 13.8 取消订单

接口：

```text
POST /api/v1/orders/{id}/cancel
```

流程：

```text
1. 校验订单存在
2. 校验订单是否允许取消
3. 未支付订单释放库存
4. 更新订单状态为 canceled
5. 记录 canceled_at
6. 写入订单日志
7. 提交事务
```

---

## 13.9 订单发货

接口：

```text
POST /api/v1/orders/{id}/ship
```

字段：

```text
express_company
express_no
```

---

## 13.10 订单完成

接口：

```text
POST /api/v1/orders/{id}/complete
```

---

# 阶段 14：售后中心

## 14.1 售后模型

表：

```text
after_sales
```

字段：

```text
id
after_sale_no
order_id
user_id
type
status
reason
refund_amount
created_at
completed_at
```

售后类型：

```text
refund_only
return_refund
exchange
resend
```

售后状态：

```text
pending_review
approved
rejected
waiting_return
returned
refunding
completed
closed
```

---

## 14.2 售后明细

表：

```text
after_sale_items
```

---

## 14.3 售后日志

表：

```text
after_sale_logs
```

---

## 14.4 申请售后

接口：

```text
POST /api/v1/after-sales
```

---

## 14.5 审核售后

接口：

```text
POST /api/v1/after-sales/{id}/approve
POST /api/v1/after-sales/{id}/reject
```

---

## 14.6 完成退款

接口：

```text
POST /api/v1/after-sales/{id}/refund
```

---

## 14.7 退货入库

接口：

```text
POST /api/v1/after-sales/{id}/return-stock
```

---

# 阶段 15：数据看板

## 15.1 看板概览

接口：

```text
GET /api/v1/dashboard/overview
```

返回：

```text
今日订单数
今日销售额
今日新增用户
待发货订单数
库存预警数量
售后待处理数量
```

---

## 15.2 订单统计

接口：

```text
GET /api/v1/dashboard/orders
```

维度：

```text
按日
按周
按月
```

---

## 15.3 销售统计

接口：

```text
GET /api/v1/dashboard/sales
```

---

## 15.4 商品销量排行

接口：

```text
GET /api/v1/dashboard/products/ranking
```

---

## 15.5 库存预警

接口：

```text
GET /api/v1/dashboard/inventory-warning
```

规则：

```text
available_stock <= warning_stock
```

---

# 阶段 16：操作日志 / 系统审计

## 16.1 操作日志模型

表：

```text
operation_logs
```

字段：

```text
id
user_id
username
module
action
method
path
ip
user_agent
request_body
response_code
status
created_at
```

---

## 16.2 登录日志模型

表：

```text
login_logs
```

字段：

```text
id
user_id
username
ip
user_agent
status
message
created_at
```

---

## 16.3 操作日志装饰器

文件：

```text
backend/app/utils/audit.py
```

示例：

```python
@audit_log(module="商品管理", action="创建商品")
def create_product():
    pass
```

---

## 16.4 日志查询接口

接口：

```text
GET /api/v1/audit/operation-logs
GET /api/v1/audit/login-logs
```

---

# 阶段 17：Docker 部署

## 17.1 后端 Dockerfile

文件：

```text
backend/Dockerfile
```

职责：

```text
安装 Python 依赖
复制项目代码
启动 uvicorn
```

---

## 17.2 docker-compose.yml

服务：

```text
backend
db
redis
nginx
```

示例结构：

```yaml
services:
  backend:
    build: ./backend
    env_file:
      - ./backend/.env
    depends_on:
      - db
      - redis

  db:
    image: postgres:16
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - db_data:/var/lib/postgresql/data

  redis:
    image: redis:7
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data

  nginx:
    image: nginx:latest
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  db_data:
  redis_data:
```

---

## 17.3 数据持久化

```text
PostgreSQL：db_data
Redis：redis_data
上传文件：uploads
日志文件：logs
```

---

# 阶段 18：Nginx 反向代理

## 18.1 Nginx 配置

文件：

```text
deploy/nginx/default.conf
```

配置：

```nginx
server {
    listen 80;
    server_name localhost;

    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /media/ {
        alias /app/media/;
    }
}
```

---

## 18.2 预留 HTTPS

后续生产环境增加：

```text
SSL 证书
HTTP 跳转 HTTPS
安全 Header
```

---

# 阶段 19：接口测试

## 19.1 基础测试

测试内容：

```text
健康检查
登录接口
获取当前用户
无 token 拦截
无权限拦截
```

---

## 19.2 业务测试

测试模块：

```text
用户
角色
权限
商品
库存
订单
售后
文件
```

---

## 19.3 核心链路测试

链路一：商品下单

```text
创建分类
创建品牌
创建商品
创建 SKU
初始化库存
创建订单
锁定库存
支付订单
扣减库存
完成订单
```

链路二：取消订单

```text
创建订单
锁定库存
取消订单
释放库存
```

链路三：售后退款

```text
创建订单
支付订单
申请售后
审核售后
完成退款
```

---

# 阶段 20：文档整理

## 20.1 README

内容：

```text
项目介绍
技术栈
目录结构
环境变量说明
本地启动方式
Docker 启动方式
Alembic 迁移命令
默认管理员账号
接口文档地址
```

---

## 20.2 部署文档

文件：

```text
docs/deploy.md
```

内容：

```text
服务器准备
Docker 安装
环境变量配置
服务启动
数据库迁移
Nginx 配置
日志查看
常见问题
```

---

## 20.3 数据库文档

文件：

```text
docs/database.md
```

内容：

```text
核心表说明
字段说明
业务状态说明
索引说明
迁移说明
```

---

# 阶段 21：生产安全与优化

## 21.1 生产环境检查

检查项：

```text
APP_DEBUG=false
SECRET_KEY 已更换
数据库密码为强密码
Redis 设置密码
CORS 不使用 *
默认管理员密码已修改
上传文件类型有限制
上传文件大小有限制
接口权限已加
日志不输出敏感信息
```

---

## 21.2 接口限流

优先接口：

```text
登录接口
上传接口
订单创建接口
```

实现：

```text
Redis + IP 限流
```

---

## 21.3 Token 黑名单

场景：

```text
退出登录
修改密码
禁用用户
强制下线
```

存储：

```text
Redis
```

---

## 21.4 数据库索引优化

重点索引：

```text
users.username
users.email
roles.code
permissions.code
orders.order_no
orders.user_id
orders.order_status
product_skus.sku_code
stocks.sku_id
operation_logs.user_id
operation_logs.created_at
```

---

# 阶段 22：最终交付

## 22.1 代码交付

```text
FastAPI 后端源码
同步 SQLAlchemy 数据库层
Alembic 迁移文件
Dockerfile
docker-compose.yml
Nginx 配置
.env.example
README.md
部署文档
数据库文档
测试用例
```

---

## 22.2 功能交付

```text
健康检查
统一响应
全局异常
日志系统
同步数据库连接
Alembic 迁移
Redis 连接
JWT 登录
当前用户
RBAC 权限
用户管理
角色管理
权限管理
菜单管理
文件上传
商品分类
品牌管理
商品 SPU
商品 SKU
商品图片
库存初始化
库存调整
库存锁定
库存释放
订单创建
订单支付
订单取消
订单发货
订单完成
售后申请
售后审核
售后退款
数据看板
操作日志
登录日志
Docker 部署
Nginx 反向代理
```

---

# 23. 推荐开发顺序总表

| 顺序 | 任务 | 依赖 | 产出 |
|---:|---|---|---|
| 1 | 初始化 Git 仓库 | 无 | 项目仓库 |
| 2 | 创建目录结构 | Git | backend/app |
| 3 | 创建 FastAPI 入口 | 项目目录 | main.py |
| 4 | 配置 requirements | 项目目录 | requirements.txt |
| 5 | 配置 .env.example | 配置规划 | 环境变量模板 |
| 6 | 创建 settings | .env | config.py |
| 7 | 创建同步数据库连接 | settings | session.py |
| 8 | 创建 Base Model | SQLAlchemy | base.py |
| 9 | 初始化 Alembic | 数据库连接 | 迁移系统 |
| 10 | 创建 Mixin | Base | 公共字段 |
| 11 | 创建统一响应 | 无 | response.py |
| 12 | 创建分页结构 | 统一响应 | pagination.py |
| 13 | 创建异常类 | 响应格式 | exceptions.py |
| 14 | 注册异常处理 | 异常类 | exception_handlers.py |
| 15 | 创建错误码 | 异常类 | error_codes.py |
| 16 | 创建日志系统 | settings | logging.py |
| 17 | 创建 Trace 中间件 | 日志 | trace.py | ----------暂时不写,用于给每个请求生成唯一ID的中间件
| 18 | 创建请求日志中间件 | Trace | request_log.py |
| 19 | 配置 CORS | settings | main.py |
| 20 | 创建 Redis 连接 | settings | redis.py |
| 21 | 封装缓存工具 | Redis | cache.py |
| 22 | 封装 Redis 锁 | Redis | lock.py |
| 23 | 创建 User 模型 | DB | users 表 |
| 24 | 生成 User 迁移 | Alembic | 迁移文件 |
| 25 | 创建密码工具 | security | 密码加密 |
| 26 | 创建 JWT 工具 | settings | token |
| 27 | 创建登录接口 | User + JWT | auth API |
| 28 | 创建当前用户依赖 | auth | get_current_user |
| 29 | 初始化管理员 | User | admin |
| 30 | 创建 Role 模型 | User | roles |
| 31 | 创建 Permission 模型 | Role | permissions |
| 32 | 创建 user_roles | User + Role | 用户角色关系 |
| 33 | 创建 role_permissions | Role + Permission | 角色权限关系 |
| 34 | 创建权限 Depends | RBAC | require_permission |
| 35 | 实现权限缓存 | Redis | 权限缓存 |
| 36 | 用户管理接口 | User + RBAC | users API |
| 37 | 角色管理接口 | Role + RBAC | roles API |
| 38 | 权限管理接口 | Permission + RBAC | permissions API |
| 39 | 菜单模型 | RBAC | menus 表 |
| 40 | 菜单管理接口 | 菜单模型 | menus API |
| 41 | 文件模型 | DB | files 表 |
| 42 | 本地上传接口 | 文件模型 | upload API |
| 43 | 文件管理接口 | 文件模型 | files API |
| 44 | 分类模型 | DB | categories |
| 45 | 分类接口 | 分类模型 | categories API |
| 46 | 品牌模型 | DB | brands |
| 47 | 品牌接口 | 品牌模型 | brands API |
| 48 | 商品 SPU 模型 | 分类 + 品牌 | products |
| 49 | 商品 SPU 接口 | 商品模型 | products API |
| 50 | 商品 SKU 模型 | 商品 | skus |
| 51 | 商品 SKU 接口 | SKU 模型 | skus API |
| 52 | 商品图片模型 | 商品 + 文件 | product_images |
| 53 | 商品图片接口 | 商品图片模型 | images API |
| 54 | 库存模型 | SKU | stocks |
| 55 | 库存流水模型 | stocks | stock_logs |
| 56 | 库存初始化 | SKU + stocks | init stock |
| 57 | 库存调整 | stock_logs | adjust |
| 58 | 库存锁定 | stocks | lock |
| 59 | 库存释放 | stocks | release |
| 60 | 订单模型 | User | orders |
| 61 | 订单明细模型 | SKU | order_items |
| 62 | 订单日志模型 | orders | order_logs |
| 63 | 创建订单 | SKU + 库存 | lock + order |
| 64 | 订单列表 | orders | order list |
| 65 | 订单详情 | orders | order detail |
| 66 | 支付订单 | 订单 + 库存 | deduct |
| 67 | 取消订单 | 订单 + 库存 | release |
| 68 | 订单发货 | 订单 | ship |
| 69 | 订单完成 | 订单 | complete |
| 70 | 售后模型 | 订单 | after_sales |
| 71 | 售后明细 | 订单明细 | after_sale_items |
| 72 | 售后日志 | 售后 | after_sale_logs |
| 73 | 申请售后 | 订单 | apply |
| 74 | 审核售后 | 售后 | approve/reject |
| 75 | 退款处理 | 售后 + 订单 | refund |
| 76 | 看板概览 | 订单/库存 | overview |
| 77 | 订单统计 | 订单 | order stats |
| 78 | 销售统计 | 订单 | sales stats |
| 79 | 商品排行 | 订单明细 | ranking |
| 80 | 库存预警 | 库存 | warning |
| 81 | 操作日志模型 | 用户 | operation_logs |
| 82 | 登录日志模型 | 用户 | login_logs |
| 83 | 操作日志装饰器 | 日志模型 | audit decorator |
| 84 | 日志查询接口 | 日志模型 | audit API |
| 85 | Dockerfile | 后端完成 | 镜像 |
| 86 | docker-compose | Dockerfile | 容器环境 |
| 87 | Nginx 配置 | Compose | 反向代理 |
| 88 | 基础测试 | 核心接口 | pytest |
| 89 | 业务测试 | 业务接口 | pytest |
| 90 | README | 项目完成 | 使用文档 |
| 91 | 部署文档 | Docker/Nginx | deploy.md |
| 92 | 数据库文档 | 数据模型 | database.md |
| 93 | 生产安全检查 | 部署前 | checklist |

---

# 24. MVP 开发建议

第一版建议完成：

```text
1. 项目基础结构
2. 同步数据库连接
3. Alembic 迁移
4. Redis 连接
5. 统一响应
6. 全局异常
7. 日志系统
8. JWT 登录
9. 用户 / 角色 / 权限
10. 文件上传
11. 商品分类
12. 商品 SPU / SKU
13. 库存初始化 / 调整
14. 创建订单
15. 模拟支付
16. 取消订单
17. 操作日志
18. Docker + Nginx 部署
```

暂时后置：

```text
复杂售后
真实支付
复杂数据看板
分仓库存
消息队列
定时任务
多租户
对象存储
```

---

# 25. 里程碑

## 里程碑 1：项目能跑

完成：

```text
FastAPI 启动
配置读取
同步数据库连接
Redis 连接
健康检查接口
```

验收：

```text
GET /health 正常
数据库连接正常
Redis 连接正常
```

---

## 里程碑 2：基础框架完成

完成：

```text
统一响应
全局异常
错误码
日志系统
Trace ID
CORS
Alembic
```

验收：

```text
接口返回统一格式
异常统一处理
请求日志正常输出
迁移命令正常执行
```

---

## 里程碑 3：认证权限完成

完成：

```text
用户表
登录接口
JWT
当前用户
角色
权限
权限 Depends
初始化管理员
```

验收：

```text
管理员可以登录
无 token 无法访问受保护接口
无权限访问返回 403
```

---

## 里程碑 4：系统管理完成

完成：

```text
用户管理
角色管理
权限管理
菜单管理
登录日志
操作日志基础
```

验收：

```text
可以创建用户
可以分配角色
可以分配权限
可以控制接口访问
```

---

## 里程碑 5：商品与文件完成

完成：

```text
文件上传
图片管理
商品分类
品牌
SPU
SKU
商品图片
商品上下架
```

验收：

```text
商品可以完整创建
商品可以绑定图片
商品可以上下架
```

---

## 里程碑 6：库存订单完成

完成：

```text
库存初始化
库存调整
库存流水
库存锁定
订单创建
订单支付
订单取消
订单发货
订单完成
```

验收：

```text
创建订单会锁库存
支付订单会扣库存
取消订单会释放库存
订单状态可以完整流转
```

---

## 里程碑 7：售后与看板完成

完成：

```text
售后申请
售后审核
售后退款
看板概览
订单统计
销售统计
商品排行
库存预警
```

验收：

```text
售后流程可以闭环
首页看板可以展示关键业务数据
```

---

## 里程碑 8：部署完成

完成：

```text
Dockerfile
docker-compose.yml
Nginx
环境变量
日志挂载
数据持久化
部署文档
```

验收：

```text
docker compose up -d 后系统可访问
Nginx 可以代理后端接口
数据库和 Redis 数据不会因容器重启丢失
```

---

# 26. 同步数据库方案注意事项

## 26.1 路由函数建议使用 def

因为数据库操作是同步的，建议接口函数直接使用普通 `def`：

```python
@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    return user_service.list_users(db)
```

不要为了形式统一全部写成 `async def`，否则同步数据库操作仍然会阻塞事件循环。

## 26.2 后台系统可以接受同步数据库

适用场景：

```text
后台管理系统
ERP
CMS
订单管理后台
库存管理后台
运营管理后台
低到中等并发业务系统
```

不适合场景：

```text
用户端高并发 API
大量长连接
大量外部 IO 聚合
实时消息服务
秒杀接口
```

如果后期出现高并发，可以：

```text
单独优化热点接口
使用 Redis 缓存
增加数据库索引
增加连接池容量
拆分用户端 API
引入异步任务
使用消息队列削峰
```

## 26.3 事务边界要清晰

需要放进同一个事务的场景：

```text
创建订单 + 锁库存 + 写订单明细 + 写订单日志
支付订单 + 扣库存 + 改订单状态 + 写订单日志
取消订单 + 释放库存 + 改订单状态 + 写订单日志
售后退款 + 改售后状态 + 改订单退款状态 + 写日志
```

## 26.4 不要在 CRUD 层随意 commit

推荐：

```text
CRUD 层只负责 add、query、update
Service 层负责 commit、rollback
```

这样复杂业务更容易控制事务。

---

# 27. 第一批立即执行任务

建议你接下来直接按这个顺序开始：

```text
1. 创建项目仓库
2. 创建 backend/app 目录
3. 创建 main.py
4. 创建 requirements.txt
5. 创建 .env.example
6. 创建 core/config.py
7. 创建 db/session.py，同步 SQLAlchemy
8. 创建 db/base.py
9. 创建 db/mixins.py
10. 初始化 Alembic
11. 创建 common/response.py
12. 创建 core/exceptions.py
13. 创建 exception_handlers.py
14. 创建 core/security.py
15. 创建 modules/user/model.py
16. 生成 users 表迁移
17. 创建 modules/auth/router.py
18. 实现登录接口
19. 创建 api/deps.py
20. 实现 get_current_user
```

完成这 20 个任务后，项目的正式后端基础就已经成型。
