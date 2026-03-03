from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_
from app.core.database import get_db
from app.core.security import get_current_user, get_current_student
from app.models.user import SysUser, TeacherClass
from app.models.student import ReadingRecord, Student, StudentChat
import aiohttp
import os

router = APIRouter(prefix="/api/reports", tags=["报告管理"])


@router.get("/pending-review")
def get_pending_review(
    grade: Optional[str] = None,
    class_name: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """待批阅报告列表（教师端）"""
    query = db.query(ReadingRecord).filter(ReadingRecord.status == 1).join(Student)
    
    # 教师权限过滤
    if current_user.role == 2:  # 教师
        teacher_classes = db.query(TeacherClass).filter_by(teacher_id=current_user.id).all()
        if not teacher_classes:
            return {"items": [], "total": 0, "page": page, "page_size": page_size}
        
        class_filters = []
        for tc in teacher_classes:
            class_filters.append(
                (Student.grade == tc.grade) & (Student.class_name == tc.class_name)
            )
        query = query.filter(or_(*class_filters))
    
    # 筛选条件
    if grade:
        query = query.filter(Student.grade == grade)
    if class_name:
        query = query.filter(Student.class_name == class_name)
    
    total = query.count()
    items = query.order_by(desc(ReadingRecord.submitted_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    result_items = []
    for record in items:
        result_items.append({
            "id": record.id,
            "student_id": record.student_id,
            "student_name": record.student.name,
            "student_no": record.student.student_no,
            "grade": record.student.grade,
            "class_name": record.student.class_name,
            "book_name": record.book_name,
            "word_count": record.word_count,
            "submitted_at": record.submitted_at.isoformat() if record.submitted_at else None,
            "chat_id": record.chat_id,
        })
    
    return {
        "items": result_items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("/generate")
async def generate_report(
    chat_id: str,
    book_name: str,
    student_id: int,
    app_id: str = "",
    db: Session = Depends(get_db),
):
    """AI生成报告草稿（学生端调用）"""
    # 验证学生
    student = db.query(Student).filter_by(id=student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 获取对话历史
    chat = db.query(StudentChat).filter_by(chat_id=chat_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    # TODO: 这里需要实际获取对话消息内容
    # 暂时使用简单的提示词
    prompt = f"""
请根据学生与AI关于《{book_name}》的对话，生成一份阅读报告。

报告应包括：
1. 书籍概述（100字左右）
2. 主要内容和情节（200-300字）
3. 个人感悟和收获（200-300字）
4. 总结（100字左右）

要求：
- 语言流畅，逻辑清晰
- 体现学生的真实理解
- 总字数600-800字
"""
    
    # 调用AI生成报告
    try:
        ai_api_key = os.getenv("AI_API_KEY", "")
        ai_api_base = os.getenv("AI_API_BASE", "https://api.deepseek.com/v1")
        ai_model = os.getenv("AI_MODEL", "deepseek-chat")
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{ai_api_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {ai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": ai_model,
                    "messages": [
                        {"role": "system", "content": "你是一个专业的阅读报告生成助手。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                }
            ) as response:
                if response.status != 200:
                    raise HTTPException(status_code=500, detail="AI生成失败")
                
                result = await response.json()
                report_content = result["choices"][0]["message"]["content"]
    except Exception as e:
        # 如果AI调用失败，返回模板
        report_content = f"""# 《{book_name}》阅读报告

## 一、书籍概述
[请在这里写下这本书的基本信息和主题]

## 二、主要内容
[请在这里总结书中的主要内容和情节]

## 三、个人感悟
[请在这里写下你的读后感和收获]

## 四、总结
[请在这里做一个简短的总结]
"""
    
    # 创建草稿
    word_count = len(report_content)
    record = ReadingRecord(
        student_id=student_id,
        book_name=book_name,
        report=report_content,
        chat_id=chat_id,
        app_id=app_id,
        word_count=word_count,
        status=0,  # 草稿
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    
    return {
        "id": record.id,
        "report": report_content,
        "word_count": word_count,
        "message": "报告草稿生成成功"
    }


@router.get("/my-reports")
def get_my_reports(
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    student_id: int = None,
    db: Session = Depends(get_db),
):
    """学生查看自己的报告列表"""
    if not student_id:
        raise HTTPException(status_code=400, detail="缺少student_id参数")
    
    query = db.query(ReadingRecord).filter_by(student_id=student_id)
    
    if status is not None:
        query = query.filter(ReadingRecord.status == status)
    
    total = query.count()
    items = query.order_by(desc(ReadingRecord.updated_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    result_items = []
    for record in items:
        result_items.append({
            "id": record.id,
            "book_name": record.book_name,
            "word_count": record.word_count,
            "score": record.score,
            "comment": record.comment,
            "status": record.status,
            "status_text": ["草稿", "已提交", "已批阅"][record.status],
            "submitted_at": record.submitted_at.isoformat() if record.submitted_at else None,
            "reviewed_at": record.reviewed_at.isoformat() if record.reviewed_at else None,
            "created_at": record.created_at.isoformat(),
        })
    
    return {
        "items": result_items,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{record_id}")
def get_report_detail(
    record_id: int,
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """查看报告详情（学生端）"""
    record = db.query(ReadingRecord).filter_by(id=record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 学生只能查看自己的报告
    if student_id and record.student_id != student_id:
        raise HTTPException(status_code=403, detail="无权查看此报告")
    
    return {
        "id": record.id,
        "book_name": record.book_name,
        "report": record.report,
        "word_count": record.word_count,
        "score": record.score,
        "comment": record.comment,
        "status": record.status,
        "chat_id": record.chat_id,
        "app_id": record.app_id,
        "submitted_at": record.submitted_at.isoformat() if record.submitted_at else None,
        "reviewed_at": record.reviewed_at.isoformat() if record.reviewed_at else None,
        "created_at": record.created_at.isoformat(),
    }


@router.put("/{record_id}")
def update_report(
    record_id: int,
    report: Optional[str] = None,
    book_name: Optional[str] = None,
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """编辑报告（学生端）"""
    record = db.query(ReadingRecord).filter_by(id=record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 学生只能编辑自己的报告
    if student_id and record.student_id != student_id:
        raise HTTPException(status_code=403, detail="无权编辑此报告")
    
    # 只能编辑草稿
    if record.status != 0:
        raise HTTPException(status_code=400, detail="只能编辑草稿状态的报告")
    
    if report is not None:
        record.report = report
        record.word_count = len(report)
    if book_name is not None:
        record.book_name = book_name
    
    record.updated_at = datetime.now()
    db.commit()
    
    return {"message": "报告更新成功"}


@router.post("/{record_id}/submit")
def submit_report(
    record_id: int,
    student_id: Optional[int] = None,
    db: Session = Depends(get_db),
):
    """提交报告（学生端）"""
    record = db.query(ReadingRecord).filter_by(id=record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 学生只能提交自己的报告
    if student_id and record.student_id != student_id:
        raise HTTPException(status_code=403, detail="无权提交此报告")
    
    # 只能提交草稿
    if record.status != 0:
        raise HTTPException(status_code=400, detail="报告已提交，无法重复提交")
    
    # 检查字数
    if record.word_count < 100:
        raise HTTPException(status_code=400, detail="报告字数不足100字")
    
    record.status = 1  # 已提交
    record.submitted_at = datetime.now()
    record.updated_at = datetime.now()
    db.commit()
    
    return {"message": "报告提交成功"}


@router.post("/{record_id}/review")
def review_report(
    record_id: int,
    score: float,
    comment: str = "",
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批阅报告（教师端）"""
    record = db.query(ReadingRecord).filter_by(id=record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="报告不存在")
    
    # 只能批阅已提交的报告
    if record.status != 1:
        raise HTTPException(status_code=400, detail="只能批阅已提交的报告")
    
    # 教师权限检查
    if current_user.role == 2:
        student = db.query(Student).filter_by(id=record.student_id).first()
        teacher_classes = db.query(TeacherClass).filter_by(teacher_id=current_user.id).all()
        allowed = any(tc.grade == student.grade and tc.class_name == student.class_name for tc in teacher_classes)
        if not allowed:
            raise HTTPException(status_code=403, detail="无权批阅此报告")
    
    # 验证分数
    if score < 0 or score > 100:
        raise HTTPException(status_code=400, detail="分数必须在0-100之间")
    
    record.score = score
    record.comment = comment
    record.is_reviewed = True
    record.reviewer_id = current_user.id
    record.reviewed_at = datetime.now()
    record.status = 2  # 已批阅
    record.updated_at = datetime.now()
    
    # 兼容旧字段
    record.is_read = True
    record.reader = current_user.name
    
    db.commit()
    
    return {"message": "批阅成功"}
