import os
import logging
import secrets
from dotenv import load_dotenv
from pydantic import BaseModel

logger = logging.getLogger(__name__)

load_dotenv()

# 每次进程启动生成随机密钥作为 fallback，生产环境务必通过环境变量 SECRET_KEY 覆盖
_DEFAULT_SECRET_KEY = secrets.token_urlsafe(32)


class Settings(BaseModel):
    APP_NAME: str = "AI Reading Platform"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() in ("true", "1", "yes")

    # Database - 默认用 SQLite 开发，生产环境切 MySQL
    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite")
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    # 生产环境务必通过环境变量 DB_PASS 设置强密码
    DB_PASS: str = os.getenv("DB_PASS", "")
    DB_NAME: str = os.getenv("DB_NAME", "ai_reading")
    DATABASE_URL: str = ""

    # Redis
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))

    # JWT - 生产环境必须通过环境变量 SECRET_KEY 设置固定密钥，否则每次重启会失效所有 token
    SECRET_KEY: str = os.getenv("SECRET_KEY", _DEFAULT_SECRET_KEY)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480

    # CORS - 生产环境通过 CORS_ORIGINS 设置允许的域名，逗号分隔
    CORS_ORIGINS: str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000,http://127.0.0.1:5173")

    # AI API
    AI_API_KEY: str = os.getenv("AI_API_KEY", "")
    AI_API_BASE: str = os.getenv("AI_API_BASE", "https://api.deepseek.com/v1")
    AI_MODEL: str = os.getenv("AI_MODEL", "deepseek-chat")

    # File upload
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.DB_TYPE == "sqlite":
            db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ai_reading.db")
            self.DATABASE_URL = f"sqlite:///{db_path}"
        else:
            self.DATABASE_URL = (
                f"mysql+pymysql://{self.DB_USER}:{self.DB_PASS}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
            )


settings = Settings()

if not os.getenv("SECRET_KEY"):
    logger.warning("⚠️  SECRET_KEY 未通过环境变量设置，正在使用随机生成的密钥。生产环境务必设置 SECRET_KEY，否则每次重启所有 token 将失效！")
