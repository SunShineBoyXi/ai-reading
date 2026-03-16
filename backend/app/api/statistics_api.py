from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import SysUser
from app.models.question import AnswerRecord
from app.models.student import Student
from app.models.class_model import ActivityLog
from pydantic import BaseModel

router = APIRouter(prefix="/api/statistics", tags=["数据统计"])


@router.get("/overview", response_model=dict)
def get_overview_statistics(
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取概览统计"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    
    # 今日活跃用户数
    today_active_students = db.query(func.count(func.distinct(ActivityLog.user_id)))\
        .filter(
            ActivityLog.user_type == 'student',
            ActivityLog.created_at >= today_start
        ).scalar() or 0
    
    today_active_teachers = db.query(func.count(func.distinct(ActivityLog.user_id)))\
        .filter(
            ActivityLog.user_type == 'teacher',
            ActivityLog.created_at >= today_start
        ).scalar() or 0
    
    # 今日新增用户
    today_new_students = db.query(func.count(Student.id))\
        .filter(Student.created_at >= today_start).scalar() or 0
    
    # 今日答题次数
    today_answers = db.query(func.count(AnswerRecord.id))\
        .filter(AnswerRecord.answer_time >= today_start).scalar() or 0
    
    # 今日AI对话次数（从活动日志统计）
    today_chats = db.query(func.count(ActivityLog.id))\
        .filter(
            ActivityLog.action == 'chat',
            ActivityLog.created_at >= today_start
        ).scalar() or 0
    
    return {
        "today_active_students": today_active_students,
        "today_active_teachers": today_active_teachers,
        "today_new_students": today_new_students,
        "today_answers": today_answers,
        "today_chats": today_chats
    }


@router.get("/daily-active", response_model=dict)
def get_daily_active_statistics(
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取日活统计"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days-1)
    
    # 按日期统计活跃用户
    result = []
    current_date = start_date
    while current_date <= end_date:
        day_start = datetime.combine(current_date, datetime.min.time())
        day_end = datetime.combine(current_date, datetime.max.time())
        
        # 学生活跃数
        student_count = db.query(func.count(func.distinct(ActivityLog.user_id)))\
            .filter(
                ActivityLog.user_type == 'student',
                ActivityLog.created_at >= day_start,
                ActivityLog.created_at <= day_end
            ).scalar() or 0
        
        # 教师活跃数
        teacher_count = db.query(func.count(func.distinct(ActivityLog.user_id)))\
            .filter(
                ActivityLog.user_type == 'teacher',
                ActivityLog.created_at >= day_start,
                ActivityLog.created_at <= day_end
            ).scalar() or 0
        
        result.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "student_count": student_count,
            "teacher_count": teacher_count,
            "total_count": student_count + teacher_count
        })
        
        current_date += timedelta(days=1)
    
    return {
        "days": days,
        "data": result
    }


@router.get("/answer-rate", response_model=dict)
def get_answer_rate_statistics(
    days: int = Query(7, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取答题率统计"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days-1)
    
    # 按日期统计答题情况
    result = []
    current_date = start_date
    while current_date <= end_date:
        day_start = datetime.combine(current_date, datetime.min.time())
        day_end = datetime.combine(current_date, datetime.max.time())
        
        # 答题次数
        answer_count = db.query(func.count(AnswerRecord.id))\
            .filter(
                AnswerRecord.answer_time >= day_start,
                AnswerRecord.answer_time <= day_end
            ).scalar() or 0
        
        # 平均正确率
        avg_correct = db.query(func.avg(AnswerRecord.score))\
            .filter(
                AnswerRecord.answer_time >= day_start,
                AnswerRecord.answer_time <= day_end
            ).scalar() or 0
        
        # 平均用时
        avg_time = db.query(func.avg(AnswerRecord.time_spent))\
            .filter(
                AnswerRecord.answer_time >= day_start,
                AnswerRecord.answer_time <= day_end
            ).scalar() or 0
        
        result.append({
            "date": current_date.strftime("%Y-%m-%d"),
            "answer_count": answer_count,
            "avg_correct_rate": round(float(avg_correct), 2) if avg_correct else 0,
            "avg_time_spent": round(float(avg_time), 2) if avg_time else 0
        })
        
        current_date += timedelta(days=1)
    
    return {
        "days": days,
        "data": result
    }


@router.get("/answer-records", response_model=dict)
def list_answer_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    student_name: Optional[str] = None,
    question_title: Optional[str] = None,
    is_correct: Optional[bool] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取答题记录列表"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(AnswerRecord)
    
    # 筛选条件
    if student_name:
        query = query.join(Student).filter(Student.name.like(f"%{student_name}%"))
    if is_correct is not None:
        query = query.filter(AnswerRecord.is_correct == is_correct)
    if start_date:
        query = query.filter(AnswerRecord.answer_time >= datetime.fromisoformat(start_date))
    if end_date:
        query = query.filter(AnswerRecord.answer_time <= datetime.fromisoformat(end_date))
    
    # 总数
    total = query.count()
    
    # 分页
    records = query.order_by(desc(AnswerRecord.answer_time))\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    
    # 组装结果
    result = []
    for record in records:
        student = db.query(Student).filter(Student.id == record.student_id).first()
        from app.models.question import Question
        question = db.query(Question).filter(Question.id == record.question_id).first()
        
        result.append({
            "id": record.id,
            "student_id": record.student_id,
            "student_name": student.name if student else "",
            "student_no": student.student_no if student else "",
            "class_name": student.class_name if student else "",
            "question_id": record.question_id,
            "question_title": question.title if question else "",
            "student_answer": record.student_answer[:100] + "..." if len(record.student_answer) > 100 else record.student_answer,
            "is_correct": record.is_correct,
            "score": record.score,
            "time_spent": record.time_spent,
            "answer_time": record.answer_time
        })
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": result
    }


@router.get("/answer-records/{record_id}", response_model=dict)
def get_answer_record_detail(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取答题记录详情"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    record = db.query(AnswerRecord).filter(AnswerRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    student = db.query(Student).filter(Student.id == record.student_id).first()
    from app.models.question import Question
    question = db.query(Question).filter(Question.id == record.question_id).first()
    
    return {
        "id": record.id,
        "student": {
            "id": student.id,
            "name": student.name,
            "student_no": student.student_no,
            "class_name": student.class_name
        } if student else None,
        "question": {
            "id": question.id,
            "title": question.title,
            "content": question.content,
            "type": question.type,
            "options": question.options,
            "answer": question.answer,
            "analysis": question.analysis,
            "difficulty": question.difficulty
        } if question else None,
        "student_answer": record.student_answer,
        "is_correct": record.is_correct,
        "score": record.score,
        "time_spent": record.time_spent,
        "answer_time": record.answer_time
    }
