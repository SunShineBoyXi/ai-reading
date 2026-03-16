from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import List, Optional
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.class_model import Class
from app.models.user import SysUser
from app.models.student import Student
from pydantic import BaseModel

router = APIRouter(prefix="/api/classes", tags=["班级管理"])


# Schemas
class ClassCreate(BaseModel):
    grade: str
    class_num: str
    class_name: str
    head_teacher_id: Optional[int] = None
    description: Optional[str] = ""
    status: int = 1


class ClassUpdate(BaseModel):
    grade: Optional[str] = None
    class_num: Optional[str] = None
    class_name: Optional[str] = None
    head_teacher_id: Optional[int] = None
    description: Optional[str] = None
    status: Optional[int] = None


class ClassResponse(BaseModel):
    id: int
    grade: str
    class_num: str
    class_name: str
    head_teacher_id: Optional[int]
    head_teacher_name: Optional[str] = None
    student_count: int
    description: str
    status: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


@router.get("/", response_model=dict)
def list_classes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    grade: Optional[str] = None,
    class_name: Optional[str] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取班级列表"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    query = db.query(Class)
    
    # 筛选条件
    if grade:
        query = query.filter(Class.grade == grade)
    if class_name:
        query = query.filter(Class.class_name.like(f"%{class_name}%"))
    if status is not None:
        query = query.filter(Class.status == status)
    
    # 总数
    total = query.count()
    
    # 分页
    classes = query.order_by(Class.grade, Class.class_num)\
        .offset((page - 1) * page_size)\
        .limit(page_size)\
        .all()
    
    # 获取班主任信息
    result = []
    for cls in classes:
        cls_dict = {
            "id": cls.id,
            "grade": cls.grade,
            "class_num": cls.class_num,
            "class_name": cls.class_name,
            "head_teacher_id": cls.head_teacher_id,
            "head_teacher_name": None,
            "student_count": cls.student_count,
            "description": cls.description,
            "status": cls.status,
            "created_at": cls.created_at,
            "updated_at": cls.updated_at
        }
        if cls.head_teacher_id:
            teacher = db.query(SysUser).filter(SysUser.id == cls.head_teacher_id).first()
            if teacher:
                cls_dict["head_teacher_name"] = teacher.name
        result.append(cls_dict)
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": result
    }


@router.post("/", response_model=ClassResponse)
def create_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """创建班级"""
    # 只有管理员可以创建
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    # 检查年级+班级号是否重复
    existing = db.query(Class).filter(
        Class.grade == class_data.grade,
        Class.class_num == class_data.class_num
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="该班级已存在")
    
    # 检查班主任是否是教师角色
    if class_data.head_teacher_id:
        teacher = db.query(SysUser).filter(SysUser.id == class_data.head_teacher_id).first()
        if not teacher or teacher.role != 2:
            raise HTTPException(status_code=400, detail="班主任必须是教师角色")
    
    # 创建班级
    new_class = Class(
        grade=class_data.grade,
        class_num=class_data.class_num,
        class_name=class_data.class_name,
        head_teacher_id=class_data.head_teacher_id,
        description=class_data.description,
        status=class_data.status
    )
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    
    # 返回结果
    result = ClassResponse.from_orm(new_class)
    if new_class.head_teacher_id:
        teacher = db.query(SysUser).filter(SysUser.id == new_class.head_teacher_id).first()
        if teacher:
            result.head_teacher_name = teacher.name
    
    return result


@router.get("/{class_id}", response_model=dict)
def get_class_detail(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """获取班级详情"""
    # 只有管理员可以访问
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")
    
    # 获取班主任信息
    head_teacher_name = None
    if cls.head_teacher_id:
        teacher = db.query(SysUser).filter(SysUser.id == cls.head_teacher_id).first()
        if teacher:
            head_teacher_name = teacher.name
    
    # 获取学生列表
    students = db.query(Student).filter(
        Student.grade == cls.grade,
        Student.class_name == cls.class_name
    ).all()
    
    student_list = [{
        "id": s.id,
        "student_no": s.student_no,
        "name": s.name,
        "created_at": s.created_at
    } for s in students]
    
    return {
        "id": cls.id,
        "grade": cls.grade,
        "class_num": cls.class_num,
        "class_name": cls.class_name,
        "head_teacher_id": cls.head_teacher_id,
        "head_teacher_name": head_teacher_name,
        "student_count": cls.student_count,
        "description": cls.description,
        "status": cls.status,
        "created_at": cls.created_at,
        "updated_at": cls.updated_at,
        "students": student_list
    }


@router.put("/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: int,
    class_data: ClassUpdate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """更新班级"""
    # 只有管理员可以更新
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")
    
    # 检查年级+班级号是否重复
    if class_data.grade or class_data.class_num:
        grade = class_data.grade or cls.grade
        class_num = class_data.class_num or cls.class_num
        existing = db.query(Class).filter(
            Class.id != class_id,
            Class.grade == grade,
            Class.class_num == class_num
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="该班级已存在")
    
    # 检查班主任
    if class_data.head_teacher_id:
        teacher = db.query(SysUser).filter(SysUser.id == class_data.head_teacher_id).first()
        if not teacher or teacher.role != 2:
            raise HTTPException(status_code=400, detail="班主任必须是教师角色")
    
    # 更新字段
    update_data = class_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(cls, key, value)
    
    db.commit()
    db.refresh(cls)
    
    # 返回结果
    result = ClassResponse.from_orm(cls)
    if cls.head_teacher_id:
        teacher = db.query(SysUser).filter(SysUser.id == cls.head_teacher_id).first()
        if teacher:
            result.head_teacher_name = teacher.name
    
    return result


@router.delete("/{class_id}")
def delete_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user)
):
    """删除班级"""
    # 只有管理员可以删除
    if current_user.role not in [0, 1]:
        raise HTTPException(status_code=403, detail="权限不足")
    
    cls = db.query(Class).filter(Class.id == class_id).first()
    if not cls:
        raise HTTPException(status_code=404, detail="班级不存在")
    
    # 检查是否有学生
    student_count = db.query(Student).filter(
        Student.grade == cls.grade,
        Student.class_name == cls.class_name
    ).count()
    
    if student_count > 0:
        raise HTTPException(status_code=400, detail="班级内有学生，无法删除，请先停用")
    
    db.delete(cls)
    db.commit()
    
    return {"message": "删除成功"}
