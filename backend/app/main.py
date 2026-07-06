from contextlib import asynccontextmanager
from typing import Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings, Settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logging_config import setup_logging
from app.db.redis import get_redis
from app.db.session import SessionLocal
from app.api.router import router as v1_router
from app.middleware.request_logging import register_request_logging
from app.db.seed import init_seed_data
from app.services.auth_service import AuthService


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # 启动：检测 Redis 是否可达
        get_redis().ping()
        # 开发阶段自动创建管理员 + 种子数据
        db = SessionLocal()
        try:
            AuthService(db).create_superuser_if_not_exists()
            init_seed_data(db)
        finally:
            db.close()
        yield
        # 关闭：释放 Redis 连接
        get_redis().close()

    app = FastAPI(
        title="FastAPI Mall Admin",
        version="1.0.0",
        description="FastAPI 商城后台管理系统",
        lifespan=lifespan,
    )

    # CORS
    origins = [o.strip() for o in settings.BACKEND_CORS_ORIGINS.split(",") if o.strip()]
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    app.include_router(v1_router, prefix=settings.API_PREFIX)

    @app.get("/status")
    def read_api_status() -> Dict[str, str]:
        return {"status": "OK"}

    register_request_logging(app)
    register_exception_handlers(app)

    return app


setup_logging()

app = create_app(settings)
