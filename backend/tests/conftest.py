"""
测试配置 - 使用 SQLite 内存数据库 + StaticPool 共享连接
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["DB_TYPE"] = "sqlite"

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.core.security import hash_password, create_access_token, create_student_token
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord, StudentChat
from app.models.discussion import ClassDiscussion, DiscussionMessage

# StaticPool 确保所有连接共享同一个内存数据库
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

@event.listens_for(test_engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session):
    from main import app

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def admin_user(db_session):
    user = SysUser(
        username="admin",
        password=hash_password("admin123"),
        name="超级管理员",
        role=0,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def teacher_user(db_session):
    user = SysUser(
        username="teacher1",
        password=hash_password("teacher123"),
        name="张老师",
        role=2,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_token(admin_user):
    return create_access_token({"sub": str(admin_user.id), "role": admin_user.role})


@pytest.fixture
def teacher_token(teacher_user):
    return create_access_token({"sub": str(teacher_user.id), "role": teacher_user.role})


@pytest.fixture
def auth_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def teacher_headers(teacher_token):
    return {"Authorization": f"Bearer {teacher_token}"}


@pytest.fixture
def sample_student(db_session):
    student = Student(
        student_no="S20240001",
        account="stu001",
        name="测试学生",
        grade="三年级",
        class_name="5班",
    )
    db_session.add(student)
    db_session.commit()
    db_session.refresh(student)
    return student


@pytest.fixture
def student_headers(sample_student):
    token = create_student_token(sample_student.id, sample_student.name)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_record(db_session, sample_student):
    record = ReadingRecord(
        student_id=sample_student.id,
        book_name="西游记",
        report="很好看的书",
        score=85.0,
    )
    db_session.add(record)
    db_session.commit()
    db_session.refresh(record)
    return record
