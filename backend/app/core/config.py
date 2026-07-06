from pathlib import Path

from pydantic_settings import BaseSettings


# .env.development 文件在 backend/ 目录下，相对于当前文件（app/core/config.py）往上两级
ENV_FILE_PATH = Path(__file__).resolve().parent.parent.parent / ".env.development"


class Settings(BaseSettings):
    model_config = {
        "env_file": str(ENV_FILE_PATH),
        "case_sensitive": True,
        "extra": "ignore",  # 忽略 .env 中未定义的字段，如 HOST、DB_HOST 等
    }

    # name
    APP_NAME: str = "FastAPI Admin Backend"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_VERSION: str = "1.0.0"

    ROOT_STR: str = "/api"
    API_V1_STR: str = '/v1'

    # JWT
    SECRET_KEY: str = "change-me"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    JWT_ALGORITHM: str = "HS256"

    # postgresql
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "shop_db"
    DB_USER: str = "shop_user"
    DB_PASSWORD: str = "123456"

    DB_ECHO: bool = False
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    # redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""

    REDIS_CACHE_EXPIRE_SECONDS: int = 3600

    # CORS
    BACKEND_CORS_ORIGINS: str = ""

    # uploads
    UPLOAD_STORAGE: str = "local"
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024

    # logs
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "logs"
    LOG_FILE: str = "app.log"
    LOG_FORMAT: str = "text"
    LOG_ROTATION: str = "100 MB"
    LOG_RETENTION: str = "30 days"

    # superuser
    FIRST_SUPERUSER_USERNAME: str = "admin"
    FIRST_SUPERUSER_PASSWORD: str = ""
    FIRST_SUPERUSER_EMAIL: str | None = None

    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @property
    def API_PREFIX(self) -> str:
        return f"{self.ROOT_STR}{self.API_V1_STR}"

settings = Settings()
