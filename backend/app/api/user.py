from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import (
    hash_password, verify_password, create_access_token,
    get_current_user, require_role,
)
from app.models.user import SysUser, TeacherClass
from app.schemas.schemas import (
    LoginRequest, TokenResponse, UserCreate, UserUpdate,
    UserOut, UserSearch, PageResponse, TeacherClassCreate, TeacherClassOut,
)

router = APIRouter(prefix="/user", tags=["用户管理"])


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(SysUser).filter(SysUser.username == req.username).first()
    if not user or not verify_password(req.password, user.password):
        raise HTTPException(status_code=400, detail="账号或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="账号已禁用")
    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(
        access_token=token, user_id=user.id, name=user.name, role=user.role
    )


@router.post("/register", response_model=UserOut)
def register(
    req: UserCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    if db.query(SysUser).filter(SysUser.username == req.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    # 管理员只能创建教师和家长
    role = req.role
    if current_user.role == 1 and role in (0, 1):
        raise HTTPException(status_code=403, detail="权限不足")
    user = SysUser(
        username=req.username,
        password=hash_password(req.password),
        name=req.name,
        class_name=req.class_name,
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/search", response_model=PageResponse)
def search_users(
    req: UserSearch,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    query = db.query(SysUser)
    # 管理员只能看教师和家长
    if current_user.role == 1:
        query = query.filter(SysUser.role.in_([2, 3]))
    if req.keyword:
        query = query.filter(
            (SysUser.username.contains(req.keyword)) | (SysUser.name.contains(req.keyword))
        )
    if req.role is not None:
        query = query.filter(SysUser.role == req.role)
    total = query.count()
    items = query.order_by(SysUser.id.desc()).offset((req.page - 1) * req.page_size).limit(req.page_size).all()
    return PageResponse(
        items=[UserOut.model_validate(u) for u in items],
        total=total, page=req.page, page_size=req.page_size,
    )


@router.post("/save", response_model=UserOut)
def save_user(
    req: UserUpdate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    user = db.query(SysUser).filter(SysUser.id == req.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    # 管理员不能操作超管和管理员
    if current_user.role == 1 and user.role in (0, 1):
        raise HTTPException(status_code=403, detail="权限不足")
    for field, val in req.model_dump(exclude_unset=True, exclude={"id"}).items():
        if field == "password" and val:
            val = hash_password(val)
        setattr(user, field, val)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/action")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    user = db.query(SysUser).filter(SysUser.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if current_user.role == 1 and user.role in (0, 1):
        raise HTTPException(status_code=403, detail="权限不足")
    db.delete(user)
    db.commit()
    return {"message": "删除成功"}


# ---- 教师班级管理 ----
@router.get("/teacher_class", response_model=list[TeacherClassOut])
def get_teacher_classes(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    return db.query(TeacherClass).filter(TeacherClass.teacher_id == teacher_id).all()


@router.post("/teacher_class", response_model=TeacherClassOut)
def add_teacher_class(
    req: TeacherClassCreate,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    tc = TeacherClass(**req.model_dump())
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return tc


@router.delete("/teacher_class")
def delete_teacher_class(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    tc = db.query(TeacherClass).filter(TeacherClass.id == class_id).first()
    if not tc:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(tc)
    db.commit()
    return {"message": "删除成功"}
