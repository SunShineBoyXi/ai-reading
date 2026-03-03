from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Float,
    ForeignKey, Index, JSON, func
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class Question(Base):
    """题目表"""
    __tablename__ = "question"
    __table_args__ = (
        Index("ix_question_status", "status"),
        Index("ix_question_category", "category"),
        Index("ix_question_difficulty", "difficulty"),
        Index("ix_question_creator", "creator_id"),
        Index("ix_question_book", "book_name"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, comment="题目标题")
    content = Column(Text, nullable=False, comment="题目内容")
    type = Column(Integer, nullable=False, comment="题目类型: 0单选 1多选 2判断 3填空 4简答")
    options = Column(JSON, nullable=True, comment="选项")
    answer = Column(Text, nullable=False, comment="参考答案")
    analysis = Column(Text, default="", comment="答案解析")
    difficulty = Column(Integer, default=2, comment="难度: 1简单 2中等 3困难")
    category = Column(String(50), default="", comment="分类")
    book_name = Column(String(200), default="", comment="关联书籍")
    creator_id = Column(Integer, ForeignKey("sys_user.id", ondelete="CASCADE"), nullable=False, comment="创建人ID")
    status = Column(Integer, default=0, comment="状态: 0草稿 1待审核 2已发布 3已下架")
    audit_user_id = Column(Integer, ForeignKey("sys_user.id", ondelete="SET NULL"), nullable=True, comment="审核人ID")
    audit_time = Column(DateTime, nullable=True, comment="审核时间")
    audit_comment = Column(Text, default="", comment="审核意见")
    use_count = Column(Integer, default=0, comment="使用次数")
    correct_rate = Column(Float, default=0, comment="正确率")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    creator = relationship("SysUser", foreign_keys=[creator_id])
    auditor = relationship("SysUser", foreign_keys=[audit_user_id])
    answer_records = relationship("AnswerRecord", back_populates="question")


class AnswerRecord(Base):
    """答题记录表"""
    __tablename__ = "answer_record"
    __table_args__ = (
        Index("ix_answer_record_student", "student_id"),
        Index("ix_answer_record_question", "question_id"),
        Index("ix_answer_record_task", "task_id"),
        Index("ix_answer_record_time", "answer_time"),
        Index("ix_answer_record_correct", "is_correct"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, comment="学生ID")
    question_id = Column(Integer, ForeignKey("question.id", ondelete="CASCADE"), nullable=False, comment="题目ID")
    task_id = Column(Integer, ForeignKey("reading_task.id", ondelete="SET NULL"), nullable=True, comment="任务ID")
    student_answer = Column(Text, nullable=False, comment="学生答案")
    is_correct = Column(Boolean, default=False, comment="是否正确")
    score = Column(Float, default=0, comment="得分")
    time_spent = Column(Integer, default=0, comment="答题用时(秒)")
    answer_time = Column(DateTime, server_default=func.now(), comment="答题时间")
    created_at = Column(DateTime, server_default=func.now())

    student = relationship("Student")
    question = relationship("Question", back_populates="answer_records")
    task = relationship("ReadingTask")


class WrongQuestion(Base):
    """错题本表"""
    __tablename__ = "wrong_question"
    __table_args__ = (
        Index("ix_wrong_question_student", "student_id"),
        Index("ix_wrong_question_question", "question_id"),
        Index("ix_wrong_question_mastered", "is_mastered"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.id", ondelete="CASCADE"), nullable=False, comment="学生ID")
    question_id = Column(Integer, ForeignKey("question.id", ondelete="CASCADE"), nullable=False, comment="题目ID")
    answer_record_id = Column(Integer, ForeignKey("answer_record.id", ondelete="CASCADE"), nullable=False, comment="答题记录ID")
    wrong_count = Column(Integer, default=1, comment="错误次数")
    last_wrong_time = Column(DateTime, server_default=func.now(), comment="最后错误时间")
    is_mastered = Column(Boolean, default=False, comment="是否已掌握")
    mastered_time = Column(DateTime, nullable=True, comment="掌握时间")
    note = Column(Text, default="", comment="学生笔记")
    created_at = Column(DateTime, server_default=func.now())

    student = relationship("Student")
    question = relationship("Question")
    answer_record = relationship("AnswerRecord")
