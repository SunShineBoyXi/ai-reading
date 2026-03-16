from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.core.security import get_current_user, require_role, create_student_token
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord
from app.utils.operation_logger import log_operation
from app.schemas.schemas import (
    StudentCreate, StudentUpdate, StudentOut, StudentSearch,
    StudentLogin, PageResponse, StatsOut,
)
from app.schemas.batch_schemas import (
    BatchDeleteRequest, BatchAssignClassRequest, 
    BatchToggleStatusRequest, BatchResetPasswordRequest,
    BatchOperationResult,
)

router = APIRouter(prefix="/srms/student", tags=["学生管理"])


def get_teacher_class_filter(db: Session, user: SysUser):
    """获取教师管理的班级列表，用于数据过滤"""
    if user.role in (0, 1):
        return None  # 超管/管理员看所有
    classes = db.query(TeacherClass).filter(TeacherClass.teacher_id == user.id).all()
    return [(c.grade, c.class_name) for c in classes]


def apply_class_filter(query, user: SysUser, db: Session):
    """对查询应用班级过滤"""
    class_filter = get_teacher_class_filter(db, user)
    if class_filter is not None:
        if not class_filter:
            return query.filter(False)  # 没有管理班级，返回空
        from sqlalchemy import or_, and_
        conditions = [and_(Student.grade == g, Student.class_name == c) for g, c in class_filter]
        query = query.filter(or_(*conditions))
    return query


@router.post("/search", response_model=PageResponse)
def search_students(
    req: StudentSearch,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    query = db.query(Student)
    query = apply_class_filter(query, current_user, db)

    if req.keyword:
        query = query.filter(
            (Student.name.contains(req.keyword)) | (Student.student_no.contains(req.keyword))
        )
    if req.grades:
        query = query.filter(Student.grade.in_(req.grades))
    if req.classes:
        query = query.filter(Student.class_name.in_(req.classes))

    total = query.count()
    reading_stats_subquery = (
        db.query(
            ReadingRecord.student_id.label("student_id"),
            func.count(ReadingRecord.id).label("reading_count"),
            func.coalesce(func.sum(ReadingRecord.score), 0).label("total_score"),
        )
        .group_by(ReadingRecord.student_id)
        .subquery()
    )

    rows = (
        query
        .outerjoin(reading_stats_subquery, reading_stats_subquery.c.student_id == Student.id)
        .with_entities(
            Student,
            func.coalesce(reading_stats_subquery.c.reading_count, 0).label("reading_count"),
            func.coalesce(reading_stats_subquery.c.total_score, 0).label("total_score"),
        )
        .order_by(Student.id.desc())
        .offset((req.page - 1) * req.page_size)
        .limit(req.page_size)
        .all()
    )

    items = []
    for student, reading_count, total_score in rows:
        out = StudentOut.model_validate(student)
        out.reading_count = reading_count
        out.total_score = float(total_score)
        items.append(out)

    return PageResponse(items=items, total=total, page=req.page, page_size=req.page_size)


@router.post("/save", response_model=StudentOut)
def save_student(
    req: StudentCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    existing = db.query(Student).filter(Student.student_no == req.student_no).first()
    if existing:
        raise HTTPException(status_code=400, detail="学号已存在")
    student = Student(**req.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.put("/save", response_model=StudentOut)
def update_student(
    req: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    student = db.query(Student).filter(Student.id == req.id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    for field, val in req.model_dump(exclude_unset=True, exclude={"id"}).items():
        setattr(student, field, val)
    db.commit()
    db.refresh(student)
    return student


@router.delete("/delete")
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    # 教师只能删除自己管理班级的学生
    class_filter = get_teacher_class_filter(db, current_user)
    if class_filter is not None and (student.grade, student.class_name) not in class_filter:
        raise HTTPException(status_code=403, detail="权限不足，只能删除自己管理班级的学生")
    db.delete(student)
    db.commit()
    return {"message": "删除成功"}


@router.get("/stats", response_model=StatsOut)
def get_stats(
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    query = db.query(Student)
    query = apply_class_filter(query, current_user, db)
    total_students = query.count()
    total_classes = query.with_entities(Student.class_name).distinct().count()
    total_grades = query.with_entities(Student.grade).distinct().count()

    # 阅读记录统计：基于同样的班级过滤
    student_ids_subq = query.with_entities(Student.id).subquery()
    record_query = db.query(ReadingRecord).filter(ReadingRecord.student_id.in_(student_ids_subq))
    total_records = record_query.count()
    read_count = record_query.filter(ReadingRecord.is_read == True).count()
    unread_count = total_records - read_count

    return StatsOut(
        total_students=total_students,
        total_classes=total_classes,
        total_grades=total_grades,
        total_records=total_records,
        read_count=read_count,
        unread_count=unread_count,
    )


@router.post("/login")
def student_login(req: StudentLogin, db: Session = Depends(get_db)):
    student = db.query(Student).filter(
        Student.student_no == req.student_no,
        Student.name == req.name,
    ).first()
    if not student:
        raise HTTPException(status_code=400, detail="学号或姓名不匹配")
    token = create_student_token(student.id, student.name)
    return {
        "id": student.id,
        "name": student.name,
        "student_no": student.student_no,
        "grade": student.grade,
        "class_name": student.class_name,
        "token": token,
    }


# ==================== 批量操作接口 ====================

@router.post("/batch-delete", response_model=BatchOperationResult)
def batch_delete_students(
    req: BatchDeleteRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批量删除学生
    
    - 超管/管理员可删除所有学生
    - 教师只能删除自己管理班级的学生
    - 使用事务确保数据一致性
    - 返回详细的成功/失败信息
    """
    success_count = 0
    fail_count = 0
    failed_items = []
    deleted_ids = []
    
    # 获取教师班级过滤
    class_filter = get_teacher_class_filter(db, current_user)
    
    try:
        for student_id in req.ids:
            try:
                student = db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    failed_items.append({
                        "id": student_id,
                        "reason": "学生不存在"
                    })
                    fail_count += 1
                    continue
                
                # 权限校验：教师只能删除自己管理班级的学生
                if class_filter is not None:
                    if (student.grade, student.class_name) not in class_filter:
                        failed_items.append({
                            "id": student_id,
                            "name": student.name,
                            "reason": "权限不足，只能删除自己管理班级的学生"
                        })
                        fail_count += 1
                        continue
                
                db.delete(student)
                deleted_ids.append(student_id)
                success_count += 1
                
            except Exception as e:
                db.rollback()
                failed_items.append({
                    "id": student_id,
                    "reason": f"删除失败: {str(e)}"
                })
                fail_count += 1
        
        db.commit()
        
        # 记录操作日志
        log_operation(
            db=db,
            user=current_user,
            operation="batch_delete_students",
            resource_type="student",
            resource_ids=deleted_ids,
            details={
                "success_count": success_count,
                "fail_count": fail_count,
                "failed_items": failed_items
            },
            request=request,
            status="success" if fail_count == 0 else "partial_success"
        )
        
    except Exception as e:
        db.rollback()
        log_operation(
            db=db,
            user=current_user,
            operation="batch_delete_students",
            resource_type="student",
            resource_ids=req.ids,
            request=request,
            status="failed",
            error_message=str(e)
        )
        raise HTTPException(status_code=500, detail=f"批量删除失败: {str(e)}")
    
    return BatchOperationResult(
        success_count=success_count,
        fail_count=fail_count,
        total=len(req.ids),
        failed_items=failed_items,
        message=f"成功删除 {success_count} 个学生，失败 {fail_count} 个"
    )


@router.post("/batch-assign-class", response_model=BatchOperationResult)
def batch_assign_class(
    req: BatchAssignClassRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批量分配班级
    
    - 超管/管理员可分配所有学生
    - 教师只能分配自己管理班级的学生
    - 使用事务确保数据一致性
    """
    success_count = 0
    fail_count = 0
    failed_items = []
    updated_ids = []
    
    # 获取教师班级过滤
    class_filter = get_teacher_class_filter(db, current_user)
    
    try:
        for student_id in req.ids:
            try:
                student = db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    failed_items.append({
                        "id": student_id,
                        "reason": "学生不存在"
                    })
                    fail_count += 1
                    continue
                
                # 权限校验：教师只能操作自己管理班级的学生
                if class_filter is not None:
                    if (student.grade, student.class_name) not in class_filter:
                        failed_items.append({
                            "id": student_id,
                            "name": student.name,
                            "reason": "权限不足，只能操作自己管理班级的学生"
                        })
                        fail_count += 1
                        continue
                
                # 更新班级信息
                student.grade = req.grade
                student.class_name = req.class_name
                updated_ids.append(student_id)
                success_count += 1
                
            except Exception as e:
                db.rollback()
                failed_items.append({
                    "id": student_id,
                    "reason": f"分配失败: {str(e)}"
                })
                fail_count += 1
        
        db.commit()
        
        # 记录操作日志
        log_operation(
            db=db,
            user=current_user,
            operation="batch_assign_class",
            resource_type="student",
            resource_ids=updated_ids,
            details={
                "grade": req.grade,
                "class_name": req.class_name,
                "success_count": success_count,
                "fail_count": fail_count
            },
            request=request,
            status="success" if fail_count == 0 else "partial_success"
        )
        
    except Exception as e:
        db.rollback()
        log_operation(
            db=db,
            user=current_user,
            operation="batch_assign_class",
            resource_type="student",
            resource_ids=req.ids,
            details={"grade": req.grade, "class_name": req.class_name},
            request=request,
            status="failed",
            error_message=str(e)
        )
        raise HTTPException(status_code=500, detail=f"批量分配班级失败: {str(e)}")
    
    return BatchOperationResult(
        success_count=success_count,
        fail_count=fail_count,
        total=len(req.ids),
        failed_items=failed_items,
        message=f"成功分配 {success_count} 个学生到 {req.grade}{req.class_name}，失败 {fail_count} 个"
    )


@router.post("/batch-toggle-status", response_model=BatchOperationResult)
def batch_toggle_status(
    req: BatchToggleStatusRequest,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批量启用/禁用学生
    
    注意：当前 Student 表没有 is_active 字段，此接口为预留功能
    如需启用，需先在数据库添加 is_active 字段
    """
    # 检查 Student 模型是否有 is_active 字段
    if not hasattr(Student, 'is_active'):
        raise HTTPException(
            status_code=501, 
            detail="Student 表缺少 is_active 字段，请先执行数据库迁移"
        )
    
    success_count = 0
    fail_count = 0
    failed_items = []
    
    class_filter = get_teacher_class_filter(db, current_user)
    
    try:
        for student_id in req.ids:
            try:
                student = db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    failed_items.append({
                        "id": student_id,
                        "reason": "学生不存在"
                    })
                    fail_count += 1
                    continue
                
                # 权限校验
                if class_filter is not None:
                    if (student.grade, student.class_name) not in class_filter:
                        failed_items.append({
                            "id": student_id,
                            "name": student.name,
                            "reason": "权限不足"
                        })
                        fail_count += 1
                        continue
                
                student.is_active = req.is_active
                success_count += 1
                
            except Exception as e:
                db.rollback()
                failed_items.append({
                    "id": student_id,
                    "reason": f"操作失败: {str(e)}"
                })
                fail_count += 1
        
        db.commit()
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量操作失败: {str(e)}")
    
    status_text = "启用" if req.is_active else "禁用"
    return BatchOperationResult(
        success_count=success_count,
        fail_count=fail_count,
        total=len(req.ids),
        failed_items=failed_items,
        message=f"成功{status_text} {success_count} 个学生，失败 {fail_count} 个"
    )


@router.post("/batch-reset-password", response_model=BatchOperationResult)
def batch_reset_password(
    req: BatchResetPasswordRequest,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批量重置密码
    
    注意：当前 Student 表没有 password 字段，此接口为预留功能
    如需启用，需先在数据库添加 password 字段
    """
    # 检查 Student 模型是否有 password 字段
    if not hasattr(Student, 'password'):
        raise HTTPException(
            status_code=501, 
            detail="Student 表缺少 password 字段，请先执行数据库迁移"
        )
    
    success_count = 0
    fail_count = 0
    failed_items = []
    
    class_filter = get_teacher_class_filter(db, current_user)
    
    # 导入密码哈希函数
    from app.core.security import hash_password
    hashed_password = hash_password(req.new_password)
    
    try:
        for student_id in req.ids:
            try:
                student = db.query(Student).filter(Student.id == student_id).first()
                if not student:
                    failed_items.append({
                        "id": student_id,
                        "reason": "学生不存在"
                    })
                    fail_count += 1
                    continue
                
                # 权限校验
                if class_filter is not None:
                    if (student.grade, student.class_name) not in class_filter:
                        failed_items.append({
                            "id": student_id,
                            "name": student.name,
                            "reason": "权限不足"
                        })
                        fail_count += 1
                        continue
                
                student.password = hashed_password
                success_count += 1
                
            except Exception as e:
                db.rollback()
                failed_items.append({
                    "id": student_id,
                    "reason": f"重置失败: {str(e)}"
                })
                fail_count += 1
        
        db.commit()
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"批量重置密码失败: {str(e)}")
    
    return BatchOperationResult(
        success_count=success_count,
        fail_count=fail_count,
        total=len(req.ids),
        failed_items=failed_items,
        message=f"成功重置 {success_count} 个学生密码，失败 {fail_count} 个"
    )
