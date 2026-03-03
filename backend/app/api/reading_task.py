from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.core.database import get_db
from app.core.security import get_current_user, get_current_student
from app.models.user import SysUser
from app.models.student import ReadingTask, ReadingRecord, Student

router = APIRouter(prefix="/api/reading-tasks", tags=["阅读任务"])


@router.get("")
def list_tasks(
    grade: Optional[str] = None,
    class_name: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """任务列表（教师只看自己班级）"""
    query = db.query(ReadingTask)
    
    # 教师权限过滤
    if current_user.role == 2:  # 教师
        teacher_classes = db.query(TeacherClass).filter_by(teacher_id=current_user.id).all()
        if not teacher_classes:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}
        
        class_filters = []
        for tc in teacher_classes:
            class_filters.append(
                (ReadingTask.grade == tc.grade) & (ReadingTask.class_name == tc.class_name)
            )
        from sqlalchemy import or_
        query = query.filter(or_(*class_filters))
    
    # 筛选条件
    if grade:
        query = query.filter(ReadingTask.grade == grade)
    if class_name:
        query = query.filter(ReadingTask.class_name == class_name)
    if status is not None:
        query = query.filter(ReadingTask.status == status)
    
    total = query.count()
    items = query.order_by(desc(ReadingTask.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    # 统计每个任务的提交情况
    result_items = []
    for task in items:
        submission_count = db.query(func.count(ReadingRecord.id)).filter(
            ReadingRecord.task_id == task.id,
            ReadingRecord.status.in_([1, 2])  # 已提交或已批阅
        ).scalar()
        
        reviewed_count = db.query(func.count(ReadingRecord.id)).filter(
            ReadingRecord.task_id == task.id,
            ReadingRecord.status == 2  # 已批阅
        ).scalar()
        
        result_items.append({
            "id": task.id,
            "title": task.title,
            "book_name": task.book_name,
            "description": task.description,
            "grade": task.grade,
            "class_name": task.class_name,
            "deadline": task.deadline.isoformat() if task.deadline else None,
            "min_words": task.min_words,
            "status": task.status,
            "created_at": task.created_at.isoformat(),
            "submission_count": submission_count,
            "reviewed_count": reviewed_count,
        })
    
    return {
        "items": result_items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("")
def create_task(
    title: str,
    book_name: str,
    description: str = "",
    grade: str = "",
    class_name: str = "",
    deadline: Optional[str] = None,
    min_words: int = 0,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """创建任务"""
    if current_user.role not in [0, 1, 2]:  # 超管、管理员、教师
        raise HTTPException(status_code=403, detail="权限不足")
    
    deadline_dt = None
    if deadline:
        try:
            deadline_dt = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
        except:
            raise HTTPException(status_code=400, detail="截止日期格式错误")
    
    task = ReadingTask(
        title=title,
        book_name=book_name,
        description=description,
        creator_id=current_user.id,
        grade=grade,
        class_name=class_name,
        deadline=deadline_dt,
        min_words=min_words,
        status=1,  # 进行中
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    
    return {
        "id": task.id,
        "title": task.title,
        "message": "任务创建成功"
    }


@router.get("/{task_id}")
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """获取任务详情"""
    task = db.query(ReadingTask).filter_by(id=task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 教师权限检查
    if current_user.role == 2:
        teacher_classes = db.query(TeacherClass).filter_by(teacher_id=current_user.id).all()
        allowed = any(tc.grade == task.grade and tc.class_name == task.class_name for tc in teacher_classes)
        if not allowed:
            raise HTTPException(status_code=403, detail="无权查看此任务")
    
    return {
        "id": task.id,
        "title": task.title,
        "book_name": task.book_name,
        "description": task.description,
        "grade": task.grade,
        "class_name": task.class_name,
        "deadline": task.deadline.isoformat() if task.deadline else None,
        "min_words": task.min_words,
        "status": task.status,
        "created_at": task.created_at.isoformat(),
    }


@router.put("/{task_id}")
def update_task(
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None,
    deadline: Optional[str] = None,
    min_words: Optional[int] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """更新任务"""
    task = db.query(ReadingTask).filter_by(id=task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 权限检查
    if current_user.role == 2 and task.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能修改自己创建的任务")
    
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if deadline is not None:
        try:
            task.deadline = datetime.fromisoformat(deadline.replace('Z', '+00:00'))
        except:
            raise HTTPException(status_code=400, detail="截止日期格式错误")
    if min_words is not None:
        task.min_words = min_words
    if status is not None:
        task.status = status
    
    task.updated_at = datetime.now()
    db.commit()
    
    return {"message": "任务更新成功"}


@router.delete("/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """删除任务"""
    task = db.query(ReadingTask).filter_by(id=task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 权限检查
    if current_user.role == 2 and task.creator_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能删除自己创建的任务")
    
    db.delete(task)
    db.commit()
    
    return {"message": "任务删除成功"}


@router.get("/{task_id}/submissions")
def get_task_submissions(
    task_id: int,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """查看任务提交情况"""
    task = db.query(ReadingTask).filter_by(id=task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    # 教师权限检查
    if current_user.role == 2:
        teacher_classes = db.query(TeacherClass).filter_by(teacher_id=current_user.id).all()
        allowed = any(tc.grade == task.grade and tc.class_name == task.class_name for tc in teacher_classes)
        if not allowed:
            raise HTTPException(status_code=403, detail="无权查看此任务")
    
    query = db.query(ReadingRecord).filter(
        ReadingRecord.task_id == task_id,
        ReadingRecord.status.in_([1, 2])  # 已提交或已批阅
    ).join(Student)
    
    total = query.count()
    items = query.order_by(desc(ReadingRecord.submitted_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    result_items = []
    for record in items:
        result_items.append({
            "id": record.id,
            "student_id": record.student_id,
            "student_name": record.student.name,
            "student_no": record.student.student_no,
            "book_name": record.book_name,
            "word_count": record.word_count,
            "score": record.score,
            "status": record.status,
            "submitted_at": record.submitted_at.isoformat() if record.submitted_at else None,
            "reviewed_at": record.reviewed_at.isoformat() if record.reviewed_at else None,
        })
    
    return {
        "items": result_items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


# 需要导入 TeacherClass
from app.models.user import TeacherClass
