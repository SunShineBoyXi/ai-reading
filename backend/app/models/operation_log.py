from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, func
from app.core.database import Base


class OperationLog(Base):
    """操作日志表"""
    __tablename__ = "operation_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True, comment="操作用户ID")
    username = Column(String(50), default="", comment="操作用户名")
    operation = Column(String(100), nullable=False, comment="操作类型")
    resource_type = Column(String(50), default="", comment="资源类型: student/task/user")
    resource_ids = Column(JSON, nullable=True, comment="操作的资源ID列表")
    details = Column(JSON, nullable=True, comment="操作详情")
    ip_address = Column(String(50), default="", comment="IP地址")
    user_agent = Column(String(500), default="", comment="User Agent")
    status = Column(String(20), default="success", comment="操作状态: success/failed")
    error_message = Column(Text, default="", comment="错误信息")
    created_at = Column(DateTime, server_default=func.now(), index=True)
