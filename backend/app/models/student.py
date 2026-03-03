from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float,
    ForeignKey, UniqueConstraint, Index, JSON, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class ReadingTask(Base):
    """阅读任务表"""
    __tablename__ = "reading_task"
    __table_args__ = (
        Index("ix_reading_task_creator_id", "creator_id"),
        Index("ix_reading_task_grade", "grade"),
        Index("ix_reading_task_class_name", "class_name"),
        Index("ix_reading_task_status", "status"),
        Index("ix_reading_task_deadline", "deadline"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment="任务标题")
    book_name = Column(String(200), nullable=False, comment="书籍名称")
    description = Column(Text, default="", comment="任务描述/要求")
    creator_id = Column(Integer, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False)
    grade = Column(String(20), default="", comment="年级")
    class_name = Column(String(50), default="", comment="班级")
    deadline = Column(DateTime, nullable=True, comment="截止日期")
    min_words = Column(Integer, default=0, comment="最少字数要求")
    status = Column(Integer, default=1, comment="状态: 0草稿 1进行中 2已结束")
    question_ids = Column(JSON, nullable=True, comment="关联题目ID列表")
    auto_score = Column(Boolean, default=False, comment="是否自动评分")
    publish_answer = Column(Boolean, default=False, comment="是否公布答案")
    answer_publish_time = Column(DateTime, nullable=True, comment="答案公布时间")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator = relationship("SysUser", back_populates="tasks_created")
    submissions = relationship("ReadingRecord", back_populates="task")


class Student(Base):
    """学生表"""
    __tablename__ = "student"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_no = Column(String(50), unique=True, nullable=False, comment="学号")
    account = Column(String(50), default="", comment="学生账号/编号")
    name = Column(String(50), nullable=False, comment="姓名")
    grade = Column(String(20), default="", index=True, comment="年级")
    class_name = Column(String(50), default="", index=True, comment="班级")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # 关联
    reading_records = relationship("ReadingRecord", back_populates="student", cascade="all, delete-orphan")
    chats = relationship("StudentChat", back_populates="student", cascade="all, delete-orphan")


class ReadingRecord(Base):
    """阅读记录表"""
    __tablename__ = "reading_record"
    __table_args__ = (
        Index("ix_reading_record_reading_time", "reading_time"),
        Index("ix_reading_record_created_at", "created_at"),
        Index("ix_reading_record_status", "status"),
        Index("ix_reading_record_reviewer_id", "reviewer_id"),
        Index("ix_reading_record_task_id", "task_id"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey("reading_task.id", ondelete="SET NULL"), nullable=True, comment="关联任务ID")
    book_name = Column(String(200), nullable=False, comment="书籍名称")
    report = Column(Text, default="", comment="阅读报告")
    chat_id = Column(String(100), default="", comment="关联AI对话ID")
    app_id = Column(String(100), default="", comment="使用的智能体ID")
    word_count = Column(Integer, default=0, comment="报告字数")
    
    # 批阅相关
    score = Column(Float, default=0, comment="评分0-100")
    comment = Column(Text, default="", comment="老师评语")
    is_reviewed = Column(Boolean, default=False, comment="是否已批阅")
    reviewer_id = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, comment="批阅人ID")
    reviewed_at = Column(DateTime, nullable=True, comment="批阅时间")
    
    # 状态管理
    status = Column(Integer, default=1, comment="状态: 0草稿 1已提交 2已批阅")
    submitted_at = Column(DateTime, nullable=True, comment="提交时间")
    
    # 兼容旧字段
    is_read = Column(Boolean, default=False, comment="是否已读（兼容旧版）")
    reader = Column(String(50), default="", comment="阅读者/批阅人（兼容旧版）")
    reading_time = Column(DateTime, nullable=True, comment="阅读时间")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    student = relationship("Student", back_populates="reading_records")
    task = relationship("ReadingTask", back_populates="submissions")
    reviewer = relationship("SysUser", foreign_keys=[reviewer_id])


class StudentChat(Base):
    """学生聊天记录表"""
    __tablename__ = "student_chat"
    __table_args__ = (
        UniqueConstraint("student_id", "chat_id", name="uq_student_chat"),
        Index("ix_student_chat_app_id", "app_id"),
        Index("ix_student_chat_created_at", "created_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, index=True)
    chat_id = Column(String(100), nullable=False, comment="聊天ID")
    app_id = Column(String(100), default="", comment="智能体ID")
    title = Column(String(200), default="", comment="聊天标题")
    created_at = Column(DateTime, server_default=func.now())

    student = relationship("Student", back_populates="chats")
