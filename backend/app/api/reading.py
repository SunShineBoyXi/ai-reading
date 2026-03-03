from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, get_current_student
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord, StudentChat
from app.models.chat_message import ChatMessage
from app.schemas.schemas import (
    ReadingRecordCreate, ReadingRecordUpdate, ReadingRecordOut,
    ReadingRecordSearch, PageResponse, ChatCreate, ChatOut,
)
from typing import Optional

router = APIRouter(prefix="/srms", tags=["阅读记录"])


# ---- 阅读记录 ----
@router.post("/readingreport/search", response_model=PageResponse)
def search_records(
    req: ReadingRecordSearch,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    query = db.query(ReadingRecord).join(Student)

    # 教师只看自己班级
    if current_user.role == 2:
        classes = db.query(TeacherClass).filter(TeacherClass.teacher_id == current_user.id).all()
        if classes:
            from sqlalchemy import or_, and_
            conditions = [and_(Student.grade == c.grade, Student.class_name == c.class_name) for c in classes]
            query = query.filter(or_(*conditions))
        else:
            query = query.filter(False)

    if req.student_id:
        query = query.filter(ReadingRecord.student_id == req.student_id)
    if req.book_name:
        query = query.filter(ReadingRecord.book_name.contains(req.book_name))

    total = query.count()
    records = query.order_by(ReadingRecord.id.desc()).offset(
        (req.page - 1) * req.page_size
    ).limit(req.page_size).all()

    items = []
    for r in records:
        out = ReadingRecordOut.model_validate(r)
        out.student_name = r.student.name if r.student else ""
        out.student_no = r.student.student_no if r.student else ""
        items.append(out)

    return PageResponse(items=items, total=total, page=req.page, page_size=req.page_size)


@router.post("/readingreport/save", response_model=ReadingRecordOut)
def save_record(
    req: ReadingRecordCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    # 校验学生存在
    student = db.query(Student).filter(Student.id == req.student_id).first()
    if not student:
        raise HTTPException(status_code=400, detail="学生不存在")
    if not req.book_name.strip():
        raise HTTPException(status_code=400, detail="书籍名称不能为空")
    if req.score < 0 or req.score > 100:
        raise HTTPException(status_code=400, detail="评分必须在0-100之间")
    record = ReadingRecord(**req.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    out = ReadingRecordOut.model_validate(record)
    out.student_name = student.name
    out.student_no = student.student_no
    return out


@router.put("/readingreport/save", response_model=ReadingRecordOut)
def update_record(
    req: ReadingRecordUpdate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    record = db.query(ReadingRecord).filter(ReadingRecord.id == req.id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    # 教师只能修改自己管理班级的学生记录
    if current_user.role == 2:
        student = record.student
        classes = db.query(TeacherClass).filter(TeacherClass.teacher_id == current_user.id).all()
        managed = [(c.grade, c.class_name) for c in classes]
        if not student or (student.grade, student.class_name) not in managed:
            raise HTTPException(status_code=403, detail="权限不足")
    for field, val in req.model_dump(exclude_unset=True, exclude={"id"}).items():
        setattr(record, field, val)
    db.commit()
    db.refresh(record)
    out = ReadingRecordOut.model_validate(record)
    out.student_name = record.student.name if record.student else ""
    out.student_no = record.student.student_no if record.student else ""
    return out


@router.delete("/readingreport/delete")
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    record = db.query(ReadingRecord).filter(ReadingRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    # 教师只能删除自己管理班级的学生记录
    if current_user.role == 2:
        student = record.student
        classes = db.query(TeacherClass).filter(TeacherClass.teacher_id == current_user.id).all()
        managed = [(c.grade, c.class_name) for c in classes]
        if not student or (student.grade, student.class_name) not in managed:
            raise HTTPException(status_code=403, detail="权限不足")
    db.delete(record)
    db.commit()
    return {"message": "删除成功"}


# ---- 班级报告 ----
@router.post("/class-reports/search", response_model=PageResponse)
def search_class_reports(
    grade: str = "", class_name: str = "", is_read: Optional[bool] = None,
    page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    query = db.query(ReadingRecord).join(Student)

    if current_user.role == 2:
        classes = db.query(TeacherClass).filter(TeacherClass.teacher_id == current_user.id).all()
        if classes:
            from sqlalchemy import or_, and_
            conditions = [and_(Student.grade == c.grade, Student.class_name == c.class_name) for c in classes]
            query = query.filter(or_(*conditions))
        else:
            query = query.filter(False)

    if grade:
        query = query.filter(Student.grade == grade)
    if class_name:
        query = query.filter(Student.class_name == class_name)
    if is_read is not None:
        query = query.filter(ReadingRecord.is_read == is_read)

    total = query.count()
    read_count = query.filter(ReadingRecord.is_read == True).count()
    records = query.order_by(ReadingRecord.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

    items = []
    for r in records:
        out = ReadingRecordOut.model_validate(r)
        out.student_name = r.student.name if r.student else ""
        out.student_no = r.student.student_no if r.student else ""
        items.append(out)

    return PageResponse(items=items, total=total, page=page, page_size=page_size)


@router.post("/class-reports/mark-read")
def mark_read(record_id: int, db: Session = Depends(get_db), current_user: SysUser = Depends(get_current_user)):
    record = db.query(ReadingRecord).filter(ReadingRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    record.is_read = True
    record.reader = current_user.name
    db.commit()
    return {"message": "已标记已读"}


@router.post("/class-reports/batch-mark-read")
def batch_mark_read(record_ids: list[int], db: Session = Depends(get_db), current_user: SysUser = Depends(get_current_user)):
    db.query(ReadingRecord).filter(ReadingRecord.id.in_(record_ids)).update(
        {"is_read": True, "reader": current_user.name}, synchronize_session=False
    )
    db.commit()
    return {"message": f"已标记{len(record_ids)}条为已读"}


# ---- 学生聊天记录 ----
@router.post("/student-chat/add", response_model=ChatOut)
def add_chat(
    req: ChatCreate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    # 强制使用 token 中的 student_id，忽略请求体中的值
    req.student_id = current_student.id
    student = current_student
    chat = StudentChat(**req.model_dump())
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


@router.get("/student-chat/by-student", response_model=list[ChatOut])
def get_chats_by_student(student_id: int, app_id: str = "", db: Session = Depends(get_db)):
    # 校验 student_id 合法性
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=400, detail="学生不存在")
    query = db.query(StudentChat).filter(StudentChat.student_id == student_id)
    if app_id:
        query = query.filter(StudentChat.app_id == app_id)
    return query.order_by(StudentChat.created_at.desc()).all()


@router.get("/student-chat/by-chat")
def get_chat_by_id(chat_id: str, db: Session = Depends(get_db)):
    chat = db.query(StudentChat).filter(StudentChat.chat_id == chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="聊天记录不存在")
    return ChatOut.model_validate(chat)


@router.get("/student-chat/messages")
def get_chat_messages(chat_id: str, db: Session = Depends(get_db)):
    """获取某个对话的所有消息"""
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.id.asc())
        .all()
    )
    return [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in msgs]
