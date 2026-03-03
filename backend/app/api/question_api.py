from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.question import Question, AnswerRecord, WrongQuestion
from app.models.user import SysUser
from app.models.student import Student
from pydantic import BaseModel

router = APIRouter(prefix="/api/questions", tags=["题目管理"])


# Schemas
class QuestionCreate(BaseModel):
    title: str
    content: str
    type: int  # 0单选 1多选 2判断 3填空 4简答
    options: Optional[dict] = None
    answer: str
    analysis: Optional[str] = ""
    difficulty: int = 2  # 1简单 2中等 3困难
    category: Optional[str] = ""
    book_name: Optional[str] = ""
    status: int = 0  # 0草稿 1待审核 2已发布


class QuestionUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    type: Optional[int] = None
    options: Optional[dict] = None
    answer: Optional[str] = None
    analysis: Optional[str] = None
    difficulty: Optional[int] = None
    category: Optional[str] = None
    book_name: Optional[str] = None
    status: Optional[int] = None


class QuestionAudit(BaseModel):
    status: int  # 2通过 0驳回
    audit_comment: Optional[str] = ""


class QuestionResponse(BaseModel):
    id: int
    title: str
    content: str
    type: int
    options: Optional[dict]
    answer: str
    analysis: str
    difficulty: int
    category: str
    book_name: str
    creator_id: int
    creator_name: Optional[str] = None
    status: int
    audit_user_id: Optional[int]
    audit_time: Optional[datetime]
    audit_comment: str
    use_count: int
    correct_rate: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=dict)
def list_questions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    title: Optional[str] = None,
    type: Optional[int] = None,
    difficulty: Optional[int] = None,
    category: Optional[str] = None,
    status: Optional[int] = None,
    book_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取题目列表"""
    # 只有管理员可以访问
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(Question)
    
    # 筛选条件
    if title:
        query = query.filter(Question.title.like(f"%{title}%"))
    if type is not None:
        query = query.filter(Question.type == type)
    if difficulty is not None:
        query = query.filter(Question.difficulty == difficulty)
    if category:
        query = query.filter(Question.category == category)
    if status is not None:
        query = query.filter(Question.status == status)
    if book_name:
        query = query.filter(Question.book_name.like(f"%{book_name}%"))
    
    # 总数
    total = query.count()
    
    # 分页
    questions = query.order_by(desc(Question.created_at))\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    
    # 获取创建人信息
    result = []
    for q in questions:
        q_dict = {
            "id": q.id,
            "title": q.title,
            "content": q.content[:100] + "..." if len(q.content) > 100 else q.content,
            "type": q.type,
            "difficulty": q.difficulty,
            "category": q.category,
            "book_name": q.book_name,
            "status": q.status,
            "use_count": q.use_count,
            "correct_rate": q.correct_rate,
            "creator_id": q.creator_id,
            "creator_name": None,
            "created_at": q.created_at
        }
        creator = db.query(SysUser).filter(SysUser.id == q.creator_id).first()
        if creator:
            q_dict["creator_name"] = creator.name
        result.append(q_dict)
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": result
    }


@router.post("/", response_model=QuestionResponse)
def create_question(
    question_data: QuestionCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建题目"""
    # 只有管理员可以创建
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 验证题目类型和选项
    if question_data.type in [0, 1, 2]:  # 单选、多选、判断
        if not question_data.options:
            raise HTTPException(status_code=400, detail="选择题必须提供选项")
    
    # 创建题目
    new_question = Question(
        title=question_data.title,
        content=question_data.content,
        type=question_data.type,
        options=question_data.options,
        answer=question_data.answer,
        analysis=question_data.analysis,
        difficulty=question_data.difficulty,
        category=question_data.category,
        book_name=question_data.book_name,
        creator_id=current_user["user_id"],
        status=question_data.status
    )
    db.add(new_question)
    db.commit()
    db.refresh(new_question)
    
    # 返回结果
    result = QuestionResponse.from_orm(new_question)
    creator = db.query(SysUser).filter(SysUser.id == new_question.creator_id).first()
    if creator:
        result.creator_name = creator.name
    
    return result


@router.get("/{question_id}", response_model=QuestionResponse)
def get_question_detail(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取题目详情"""
    # 只有管理员可以访问
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    # 返回结果
    result = QuestionResponse.from_orm(question)
    creator = db.query(SysUser).filter(SysUser.id == question.creator_id).first()
    if creator:
        result.creator_name = creator.name
    
    return result


@router.put("/{question_id}", response_model=QuestionResponse)
def update_question(
    question_id: int,
    question_data: QuestionUpdate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新题目"""
    # 只有管理员可以更新
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    # 更新字段
    update_data = question_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(question, key, value)
    
    db.commit()
    db.refresh(question)
    
    # 返回结果
    result = QuestionResponse.from_orm(question)
    creator = db.query(SysUser).filter(SysUser.id == question.creator_id).first()
    if creator:
        result.creator_name = creator.name
    
    return result


@router.post("/{question_id}/audit")
def audit_question(
    question_id: int,
    audit_data: QuestionAudit,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """审核题目"""
    # 只有管理员可以审核
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    if question.status != 1:
        raise HTTPException(status_code=400, detail="只能审核待审核状态的题目")
    
    # 更新审核信息
    question.status = audit_data.status
    question.audit_user_id = current_user["user_id"]
    question.audit_time = datetime.now()
    question.audit_comment = audit_data.audit_comment
    
    db.commit()
    
    return {"message": "审核成功"}


@router.delete("/{question_id}")
def delete_question(
    question_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除题目"""
    # 只有管理员可以删除
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    question = db.query(Question).filter(Question.id == question_id).first()
    if not question:
        raise HTTPException(status_code=404, detail="题目不存在")
    
    # 检查是否被使用
    if question.use_count > 0:
        raise HTTPException(status_code=400, detail="题目已被使用，无法删除，请下架")
    
    db.delete(question)
    db.commit()
    
    return {"message": "删除成功"}


@router.get("/statistics/overview", response_model=dict)
def get_question_statistics(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取题目统计"""
    # 只有管理员可以访问
    if current_user["role"] not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 总数统计
    total = db.query(Question).count()
    draft = db.query(Question).filter(Question.status == 0).count()
    pending = db.query(Question).filter(Question.status == 1).count()
    published = db.query(Question).filter(Question.status == 2).count()
    offline = db.query(Question).filter(Question.status == 3).count()
    
    # 按类型统计
    type_stats = db.query(
        Question.type,
        func.count(Question.id).label('count')
    ).group_by(Question.type).all()
    
    # 按难度统计
    difficulty_stats = db.query(
        Question.difficulty,
        func.count(Question.id).label('count')
    ).group_by(Question.difficulty).all()
    
    # 使用排行
    top_used = db.query(Question).order_by(desc(Question.use_count)).limit(10).all()
    
    # 正确率最低
    low_correct = db.query(Question)\
        .filter(Question.use_count >= 10)\
        .order_by(Question.correct_rate)\
        .limit(10).all()
    
    return {
        "total": total,
        "by_status": {
            "draft": draft,
            "pending": pending,
            "published": published,
            "offline": offline
        },
        "by_type": [{"type": t, "count": c} for t, c in type_stats],
        "by_difficulty": [{"difficulty": d, "count": c} for d, c in difficulty_stats],
        "top_used": [{
            "id": q.id,
            "title": q.title,
            "use_count": q.use_count
        } for q in top_used],
        "low_correct": [{
            "id": q.id,
            "title": q.title,
            "correct_rate": q.correct_rate,
            "use_count": q.use_count
        } for q in low_correct]
    }
