from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, get_current_student
from app.models.user import SysUser
from app.models.student import Student
from app.models.discussion import ClassDiscussion, DiscussionMessage
from app.schemas.schemas import (
    DiscussionCreate, DiscussionOut, MessageCreate, MessageOut,
    VerifyAccessCode, PageResponse,
)

router = APIRouter(prefix="/srms/discussions", tags=["班级讨论"])


@router.get("/", response_model=PageResponse)
def list_discussions(
    keyword: str = "", grade: str = "", class_name: str = "",
    page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db),
):
    query = db.query(ClassDiscussion)
    if keyword:
        query = query.filter(ClassDiscussion.title.contains(keyword))
    if grade:
        query = query.filter(ClassDiscussion.grade == grade)
    if class_name:
        query = query.filter(ClassDiscussion.class_name == class_name)

    total = query.count()
    # 置顶优先，然后按创建时间倒序
    discussions = query.order_by(
        ClassDiscussion.is_pinned.desc(),
        ClassDiscussion.pinned_at.desc(),
        ClassDiscussion.created_at.desc(),
    ).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for d in discussions:
        msg_count = db.query(func.count(DiscussionMessage.id)).filter(
            DiscussionMessage.discussion_id == d.id
        ).scalar()
        out = DiscussionOut.model_validate(d)
        out.message_count = msg_count
        out.creator_name = d.creator.name if d.creator else ""
        items.append(out)

    return PageResponse(items=items, total=total, page=page, page_size=page_size)


@router.post("/", response_model=DiscussionOut)
def create_discussion(
    req: DiscussionCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    discussion = ClassDiscussion(
        **req.model_dump(),
        creator_id=current_user.id,
    )
    db.add(discussion)
    db.commit()
    db.refresh(discussion)
    out = DiscussionOut.model_validate(discussion)
    out.creator_name = current_user.name
    return out


@router.get("/{discussion_id}")
def get_discussion(
    discussion_id: int,
    db: Session = Depends(get_db),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    # 私有讨论未验证访问码前，只返回基本信息
    if not d.is_public:
        return {"id": d.id, "title": d.title, "is_public": d.is_public, "mode": d.mode}
    msg_count = db.query(func.count(DiscussionMessage.id)).filter(
        DiscussionMessage.discussion_id == d.id
    ).scalar()
    out = DiscussionOut.model_validate(d)
    out.message_count = msg_count
    out.creator_name = d.creator.name if d.creator else ""
    return out


@router.put("/{discussion_id}", response_model=DiscussionOut)
def update_discussion(
    discussion_id: int,
    req: DiscussionCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    for field, val in req.model_dump().items():
        setattr(d, field, val)
    db.commit()
    db.refresh(d)
    out = DiscussionOut.model_validate(d)
    out.creator_name = d.creator.name if d.creator else ""
    return out


@router.delete("/{discussion_id}")
def delete_discussion(
    discussion_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    db.delete(d)
    db.commit()
    return {"message": "删除成功"}


# ---- 置顶 ----
@router.post("/{discussion_id}/pin")
def toggle_pin(
    discussion_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    from datetime import datetime
    d.is_pinned = not d.is_pinned
    d.pinned_at = datetime.now() if d.is_pinned else None
    db.commit()
    return {"is_pinned": d.is_pinned}


# ---- 访问码验证 ----
@router.post("/{discussion_id}/verify")
def verify_access(
    discussion_id: int,
    req: VerifyAccessCode,
    db: Session = Depends(get_db),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    if d.access_code != req.access_code:
        raise HTTPException(status_code=400, detail="访问码错误")
    return {"message": "验证通过"}


# ---- 消息 ----
@router.get("/{discussion_id}/messages", response_model=list[MessageOut])
def list_messages(
    discussion_id: int,
    page: int = 1, page_size: int = 50,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    messages = db.query(DiscussionMessage).filter(
        DiscussionMessage.discussion_id == discussion_id
    ).order_by(DiscussionMessage.sent_at.asc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()

    items = []
    for m in messages:
        out = MessageOut.model_validate(m)
        out.sender_name = m.sender.name if m.sender else ""
        items.append(out)
    return items


@router.post("/{discussion_id}/messages", response_model=MessageOut)
def send_message(
    discussion_id: int,
    req: MessageCreate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    sender_id = current_student.id
    if req.content.strip() == "":
        raise HTTPException(status_code=400, detail="消息内容不能为空")
    msg = DiscussionMessage(
        discussion_id=discussion_id,
        sender_id=sender_id,
        content=req.content,
        msg_type=req.msg_type,
        stance=req.stance,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    out = MessageOut.model_validate(msg)
    out.sender_name = msg.sender.name if msg.sender else ""
    return out


# ---- AI总结 ----
@router.post("/{discussion_id}/summarize")
def summarize_discussion(
    discussion_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    d = db.query(ClassDiscussion).filter(ClassDiscussion.id == discussion_id).first()
    if not d:
        raise HTTPException(status_code=404, detail="讨论不存在")
    # AI总结功能预留，需要接入AI API后实现
    return {"message": "AI总结功能待接入", "discussion_id": discussion_id}
