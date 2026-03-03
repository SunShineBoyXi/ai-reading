import logging
from fastapi import FastAPI
from app.core.middleware import internal_server_error_handler
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import engine, Base
from app.core.config import settings
from app.api import (
    user, student, reading, discussion, ai_chat, 
    files, ranking, bulk_import, admin_chat,
    reading_task, report, class_api, question_api, statistics_api
)

# 配置基础日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# 创建所有表
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
app.add_exception_handler(Exception, internal_server_error_handler)

# CORS - 生产环境通过 CORS_ORIGINS 环境变量配置允许的域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(user.router)
app.include_router(student.router)
app.include_router(reading.router)
app.include_router(discussion.router)
app.include_router(ai_chat.router)
app.include_router(files.router)
app.include_router(ranking.router)
app.include_router(bulk_import.router)
app.include_router(admin_chat.router)
app.include_router(reading_task.router)
app.include_router(report.router)
app.include_router(class_api.router)
app.include_router(question_api.router)
app.include_router(statistics_api.router)


@app.get("/")
def root():
    return {"message": "AI Reading Platform API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}
