from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean,
    ForeignKey, JSON, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class ClassDiscussion(Base):
    """班级讨论表"""
    __tablename__ = "class_discussion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="讨论标题")
    description = Column(Text, default="", comment="讨论描述")
    creator_id = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, index=True)
    grade = Column(String(20), default="", index=True, comment="年级")
    class_name = Column(String(50), default="", index=True, comment="班级")
    mode = Column(Integer, default=0, comment="模式: 0普通 1辩论 2故事")
    is_public = Column(Boolean, default=True, comment="是否公开")
    access_code = Column(String(4), default="", comment="访问码4位数字")
    ai_summary = Column(Text, default="", comment="AI总结")
    story_tags = Column(JSON, default=list, comment="故事标签")
    is_pinned = Column(Boolean, default=False, comment="是否置顶")
    pinned_at = Column(DateTime, nullable=True, comment="置顶时间")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator = relationship("SysUser", back_populates="discussions_created")
    messages = relationship("DiscussionMessage", back_populates="discussion", cascade="all, delete-orphan")


class DiscussionMessage(Base):
    """讨论消息表"""
    __tablename__ = "discussion_message"

    id = Column(Integer, primary_key=True, autoincrement=True)
    discussion_id = Column(Integer, ForeignKey("class_discussion.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("student.id", ondelete="SET NULL"), nullable=True, index=True)
    content = Column(Text, nullable=False, comment="消息内容")
    msg_type = Column(String(20), default="text", comment="类型: text/image/file")
    stance = Column(String(50), default="", comment="辩论立场或故事标签")
    sent_at = Column(DateTime, server_default=func.now())

    discussion = relationship("ClassDiscussion", back_populates="messages")
    sender = relationship("Student")
