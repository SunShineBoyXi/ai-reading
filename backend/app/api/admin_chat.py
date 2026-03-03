from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import SysUser
from app.models.student import Student, StudentChat
from app.models.chat_message import ChatMessage
from app.schemas.schemas import PageResponse

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---- Schemas ----

class AdminChatItem(BaseModel):
    chat_id: str
    student_name: str
    student_no: str
    app_id: str
    title: str
    created_at: Optional[datetime] = None
    message_count: int = 0


class AdminChatMessageItem(BaseModel):
    role: str
    content: str
    created_at: Optional[datetime] = None


router = APIRouter(prefix="/api/admin/chats", tags=["管理端-聊天记录"])


@router.get("", response_model=PageResponse)
def list_chats(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    student_name: Optional[str] = None,
    app_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """获取所有学生聊天记录列表，支持分页和筛选"""
    # 子查询：每个 chat_id 的消息数
    msg_count_sub = (
        db.query(
            ChatMessage.chat_id,
            func.count(ChatMessage.id).label("message_count"),
        )
        .group_by(ChatMessage.chat_id)
        .subquery()
    )

    query = (
        db.query(
            StudentChat.chat_id,
            Student.name.label("student_name"),
            Student.student_no,
            StudentChat.app_id,
            StudentChat.title,
            StudentChat.created_at,
            func.coalesce(msg_count_sub.c.message_count, 0).label("message_count"),
        )
        .join(Student, Student.id == StudentChat.student_id)
        .outerjoin(msg_count_sub, msg_count_sub.c.chat_id == StudentChat.chat_id)
    )

    if student_name:
        query = query.filter(Student.name.contains(student_name))
    if app_id:
        query = query.filter(StudentChat.app_id == app_id)

    total = query.count()
    rows = (
        query.order_by(StudentChat.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    items = [
        AdminChatItem(
            chat_id=r.chat_id,
            student_name=r.student_name,
            student_no=r.student_no,
            app_id=r.app_id,
            title=r.title,
            created_at=r.created_at,
            message_count=r.message_count,
        )
        for r in rows
    ]

    return PageResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{chat_id}/messages")
def get_chat_messages(
    chat_id: str,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """获取某个聊天的所有消息"""
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )

    return {
        "code": 200,
        "message": "success",
        "data": [
            AdminChatMessageItem(
                role=m.role,
                content=m.content,
                created_at=m.created_at,
            ).model_dump()
            for m in messages
        ],
    }
