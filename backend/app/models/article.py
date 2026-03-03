from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float,
    ForeignKey, Index, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class Article(Base):
    """文章表"""
    __tablename__ = "article"
    __table_args__ = (
        Index("ix_article_status", "status"),
        Index("ix_article_category", "category"),
        Index("ix_article_creator", "creator_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="文章标题")
    author = Column(String(50), default="", comment="作者")
    content = Column(Text, nullable=False, comment="文章内容")
    category = Column(String(50), default="", comment="分类")
    word_count = Column(Integer, default=0, comment="字数")
    status = Column(Integer, default=0, comment="状态: 0草稿 1待审核 2已发布 3已下架")
    read_count = Column(Integer, default=0, comment="阅读次数")
    audit_user_id = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, comment="审核人ID")
    audit_time = Column(DateTime, nullable=True, comment="审核时间")
    audit_comment = Column(Text, default="", comment="审核意见")
    creator_id = Column(Integer, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False, comment="创建人ID")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator = relationship("SysUser", foreign_keys=[creator_id])
    auditor = relationship("SysUser", foreign_keys=[audit_user_id])
