# 电商后台管理系统 — 认证权限体系设计

## 概述

面向运营/管理员的电商后台管理系统。第一阶段先完成用户认证 + RBAC 权限体系，后续再上业务模块。

技术选型：同步数据库（`psycopg2-binary` + `SQLAlchemy` sync），因为后台管理系统是低并发 + 复杂查询场景，同步写法更直观，不用 await。

## Phase 1：基础设施（数据库 + 工程骨架）

### 1.1 数据库连接层
- [ ] 安装 `psycopg2-binary`
- [x] 新建 `app/db/session.py` — 同步引擎 + session 工厂（已完成）
- [ ] 新建 `app/db/base.py` — SQLAlchemy Base，含通用字段（id、created_at、updated_at）
- [ ] 在 `alembic/env.py` 中注入 `target_metadata`，从 `app.core.config.settings` 读取 `DATABASE_URL`

### 1.2 工程骨架
- [ ] 新建 `app/models/__init__.py`
- [ ] 新建 `app/schemas/__init__.py`
- [ ] 新建 `app/api/__init__.py` + `app/api/v1/__init__.py` + router 挂载
- [ ] 新建 `app/services/__init__.py`
- [ ] 新建 `app/deps.py` — 公共依赖（get_db、get_current_user 占位）
- [ ] 统一响应格式 `app/schemas/response.py` — `{ code, message, data }`
- [ ] 全局异常处理中间件，挂到 `app/main.py`
- [ ] CORS 中间件挂载（读 `BACKEND_CORS_ORIGINS`）
- [ ] Redis 连接池 `app/db/redis.py`

## Phase 2：用户认证

### 2.1 User 数据模型 + 迁移
- [ ] 新建 `app/models/user.py` — User 模型（username、email、hashed_password、is_active、is_superuser）
- [ ] 生成并执行第一次 Alembic 迁移

### 2.2 密码与 Token 工具
- [ ] `app/utils/security.py` — bcrypt 密码哈希 + 校验
- [ ] `app/utils/jwt.py` — access_token 生成、refresh_token 生成、token 解码校验

### 2.3 登录与认证接口
- [ ] `app/schemas/auth.py` — LoginRequest、TokenResponse
- [ ] `app/services/auth_service.py` — login 逻辑（查用户、验密码、发 token）
- [ ] `app/api/v1/auth.py` — `POST /auth/login`
- [ ] `POST /auth/refresh` — refresh_token 换发新 access_token
- [ ] `GET /auth/me` — 返回当前登录用户信息
- [ ] `app/deps.py` — `get_current_user` 依赖（从 Header 取 token、解码、查用户）

### 2.4 Token 黑名单（登出）
- [ ] `POST /auth/logout` — 将 token 写入 Redis 黑名单（key = token_jti，过期时间 = token 剩余有效期）
- [ ] 在 `get_current_user` 依赖中增加黑名单校验

## Phase 3：用户管理 CRUD

### 3.1 基础 CRUD
- [ ] `app/schemas/user.py` — UserCreate、UserUpdate、UserResponse
- [ ] `app/services/user_service.py` — 创建、列表（分页）、详情、更新、删除
- [ ] `app/api/v1/users.py`
  - `POST /users` — 创建用户
  - `GET /users` — 分页列表（含搜索/排序）
  - `GET /users/{id}` — 用户详情
  - `PUT /users/{id}` — 更新用户
  - `DELETE /users/{id}` — 删除用户

### 3.2 附加操作
- [ ] `PUT /users/{id}/password` — 修改密码
- [ ] `PATCH /users/{id}/status` — 启用/停用用户
- [ ] 初始化超级管理员脚本（用 `.env` 里的 `FIRST_SUPERUSER_*` 创建默认 admin）

## Phase 4：角色管理 CRUD

### 4.1 数据模型
- [ ] `app/models/role.py` — Role 模型（name、description）
- [ ] `app/models/user_role.py` — user_role 多对多关联表
- [ ] 生成并执行迁移

### 4.2 角色 CRUD
- [ ] `app/schemas/role.py` — RoleCreate、RoleUpdate、RoleResponse
- [ ] `app/services/role_service.py` — 创建、列表、详情、更新、删除
- [ ] `app/api/v1/roles.py`
  - `POST /roles`
  - `GET /roles`
  - `GET /roles/{id}`
  - `PUT /roles/{id}`
  - `DELETE /roles/{id}`

### 4.3 用户-角色关联
- [ ] `PUT /users/{id}/roles` — 为用户分配角色
- [ ] `GET /users/{id}/roles` — 查看用户拥有的角色

## Phase 5：权限管理

### 5.1 数据模型
- [ ] `app/models/permission.py` — Permission 模型（name、code、resource、action）
- [ ] `app/models/role_permission.py` — role_permission 多对多关联表
- [ ] 生成并执行迁移

### 5.2 权限接口
- [ ] `app/schemas/permission.py`
- [ ] `app/services/permission_service.py`
- [ ] `app/api/v1/permissions.py`
  - `POST /permissions`
  - `GET /permissions`
  - `PUT /roles/{id}/permissions` — 为角色分配权限

### 5.3 权限校验依赖
- [ ] `app/deps.py` — `require_permission(code: str)` 依赖（读当前用户的角色 → 查角色拥有的权限 → 判断是否包含所需 code）
- [ ] 可缓存角色权限到 Redis，减少每次请求查库

### 5.4 权限种子数据
- [ ] 预定义权限清单（product:read、product:write、order:read、order:write、user:read、user:write、role:read、role:write）
- [ ] 预定义角色：超级管理员（全部权限）、运营编辑（商品+订单读写）、只读查看者
- [ ] 启动时自动初始化种子数据（幂等，已存在则跳过）

## Phase 6：工程增强

- [ ] 操作日志记录（谁在什么时候做了什么）
- [ ] 请求日志中间件（记录每个请求的耗时、状态码）
- [ ] 给已有接口统一加上权限依赖（user 接口需要 `user:read` / `user:write` 等）

## 后续可接的业务模块

做完 Phase 1-6 之后，按同样模式（model → schema → service → router）依次加：

1. **商品管理** — 分类（树形）、品牌、商品（含 SKU、规格）、库存
2. **订单管理** — 订单、订单明细、物流追踪、退款
3. **营销模块** — 优惠券、满减活动
4. **内容管理** — 轮播图、公告
5. **数据报表** — 订单统计、用户增长、商品销量排行
