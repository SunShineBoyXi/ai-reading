from datetime import datetime, timedelta
from typing import Optional
import jwt
from jwt.exceptions import PyJWTError as JWTError
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.models.user import SysUser
from app.models.student import Student

security = HTTPBearer()

STUDENT_TOKEN_EXPIRE_DAYS = 7  # 学生 token 有效期 7 天


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_student_token(student_id: int, student_name: str) -> str:
    """生成学生端 JWT，payload 带 type=student 区分管理端"""
    data = {
        "sub": str(student_id),
        "name": student_name,
        "type": "student",
    }
    expire = datetime.utcnow() + timedelta(days=STUDENT_TOKEN_EXPIRE_DAYS)
    data.update({"exp": expire})
    return jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="无效的token")


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> SysUser:
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="无效的token")
    user = db.query(SysUser).filter(SysUser.id == int(user_id)).first()
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="用户不存在或已禁用")
    return user


def get_current_student(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> Student:
    """解析学生 JWT，验证 type=student，返回 Student 对象"""
    payload = decode_token(credentials.credentials)
    token_type = payload.get("type")
    if token_type != "student":
        raise HTTPException(status_code=401, detail="非学生token")
    student_id = payload.get("sub")
    if not student_id:
        raise HTTPException(status_code=401, detail="无效的token")
    student = db.query(Student).filter(Student.id == int(student_id)).first()
    if not student:
        raise HTTPException(status_code=401, detail="学生不存在")
    return student


def require_role(*roles: int):
    """权限装饰器: require_role(0, 1) 表示仅超管和管理员可访问"""
    def checker(current_user: SysUser = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="权限不足")
        return current_user
    return checker
