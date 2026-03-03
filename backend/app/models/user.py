from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float,
    ForeignKey, UniqueConstraint, JSON, Enum as SAEnum, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class SysUser(Base):
    """系统用户表 - 管理端登录"""
    __tablename__ = "sys_user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, comment="账号")
    password = Column(String(255), nullable=False, comment="密码hash")
    name = Column(String(50), nullable=False, comment="姓名")
    class_name = Column(String(50), default="", comment="班级名称")
    role = Column(Integer, default=2, comment="权限: 0超管 1管理员 2教师 3家长")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # 关联
    teacher_classes = relationship("TeacherClass", back_populates="teacher", cascade="all, delete-orphan")
    discussions_created = relationship("ClassDiscussion", back_populates="creator")
    tasks_created = relationship("ReadingTask", back_populates="creator")


class TeacherClass(Base):
    """教师班级关联表"""
    __tablename__ = "teacher_class"
    __table_args__ = (
        UniqueConstraint("teacher_id", "grade", "class_num", name="uq_teacher_grade_class"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    teacher_id = Column(Integer, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False)
    grade = Column(String(20), nullable=False, comment="年级")
    class_num = Column(String(20), nullable=False, comment="班级号")
    class_name = Column(String(50), nullable=False, comment="完整班级名 如三年级5班")
    is_primary = Column(Boolean, default=False, comment="是否主班级")
    created_at = Column(DateTime, server_default=func.now())

    teacher = relationship("SysUser", back_populates="teacher_classes")
