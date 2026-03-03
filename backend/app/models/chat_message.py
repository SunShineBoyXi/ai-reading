from sqlalchemy import (
    Column, Integer, String, Text, DateTime, func
)
from app.core.database import Base


class ChatMessage(Base):
    """AI 对话消息表 - 存储每轮对话的消息"""
    __tablename__ = "chat_message"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chat_id = Column(String(100), nullable=False, index=True, comment="对话ID")
    role = Column(String(20), nullable=False, comment="角色: user/assistant/system")
    content = Column(Text, nullable=False, comment="消息内容")
    student_id = Column(Integer, nullable=True, comment="学生ID（可选）")
    created_at = Column(DateTime, server_default=func.now())
