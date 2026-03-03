from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean,
    ForeignKey, Index, UniqueConstraint, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class Class(Base):
    """班级表"""
    __tablename__ = "class"
    __table_args__ = (
        Index("ix_class_grade", "grade"),
        Index("ix_class_name", "class_name"),
        Index("ix_class_head_teacher", "head_teacher_id"),
        UniqueConstraint("grade", "class_num", name="uq_grade_class"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    grade = Column(String(20), nullable=False, comment="年级")
    class_num = Column(String(20), nullable=False, comment="班级号")
    class_name = Column(String(50), nullable=False, comment="完整班级名")
    head_teacher_id = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, comment="班主任ID")
    student_count = Column(Integer, default=0, comment="学生人数")
    description = Column(Text, default="", comment="班级描述")
    status = Column(Integer, default=1, comment="状态: 0停用 1启用")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    head_teacher = relationship("SysUser", foreign_keys=[head_teacher_id])


class ActivityLog(Base):
    """活动日志表"""
    __tablename__ = "activity_log"
    __table_args__ = (
        Index("ix_activity_log_user", "user_type", "user_id"),
        Index("ix_activity_log_action", "action"),
        Index("ix_activity_log_created", "created_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_type = Column(String(20), nullable=False, comment="用户类型: student/teacher/admin")
    user_id = Column(Integer, nullable=False, comment="用户ID")
    action = Column(String(50), nullable=False, comment="行为类型: login/logout/read/answer/chat")
    detail = Column(Text, default="", comment="行为详情JSON")
    ip = Column(String(50), default="", comment="IP地址")
    user_agent = Column(String(500), default="", comment="浏览器信息")
    created_at = Column(DateTime, server_default=func.now())


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = "system_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(100), unique=True, nullable=False, comment="配置键")
    config_value = Column(Text, nullable=False, comment="配置值")
    config_type = Column(String(20), default="string", comment="配置类型: string/int/float/bool/json")
    description = Column(String(500), default="", comment="配置说明")
    is_public = Column(Boolean, default=False, comment="是否公开")
    updated_by = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, comment="更新人ID")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    updater = relationship("SysUser")


class RankingCache(Base):
    """排行榜缓存表"""
    __tablename__ = "ranking_cache"
    __table_args__ = (
        Index("ix_ranking_type_dimension", "ranking_type", "dimension"),
        Index("ix_ranking_scope", "scope"),
        Index("ix_ranking_time_range", "time_range"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    ranking_type = Column(String(50), nullable=False, comment="排行类型: class/grade/school")
    dimension = Column(String(50), nullable=False, comment="排行维度: reading/answer/correct_rate/score")
    scope = Column(String(100), nullable=False, comment="范围")
    time_range = Column(String(20), nullable=False, comment="时间范围: week/month/all")
    ranking_data = Column(Text, nullable=False, comment="排行数据JSON")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
