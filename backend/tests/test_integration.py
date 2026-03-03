"""
集成测试 - 端到端业务流程验证
覆盖：用户注册→登录→功能使用、管理员创建课程→学生加入→阅读→提交 等完整流程
"""
import pytest
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord, StudentChat
from app.models.discussion import ClassDiscussion, DiscussionMessage
from app.core.security import hash_password


class TestUserAuthFlow:
    """用户认证完整流程：注册→登录→获取token→使用功能"""

    def test_admin_register_teacher_then_login(self, client, auth_headers, db_session):
        """管理员注册教师 → 教师登录 → 获取 token → 访问受保护资源"""
        # Step 1: 管理员创建教师账号
        resp = client.post("/user/register", json={
            "username": "flow_teacher",
            "password": "teacher_pass",
            "name": "流程测试教师",
            "role": 2,
        }, headers=auth_headers)
        assert resp.status_code == 200
        teacher_data = resp.json()
        assert teacher_data["username"] == "flow_teacher"
        assert teacher_data["role"] == 2

        # Step 2: 教师登录
        resp = client.post("/user/login", json={
            "username": "flow_teacher",
            "password": "teacher_pass",
        })
        assert resp.status_code == 200
        token_data = resp.json()
        assert "access_token" in token_data
        assert token_data["name"] == "流程测试教师"
        assert token_data["role"] == 2
        teacher_token = token_data["access_token"]
        teacher_headers = {"Authorization": f"Bearer {teacher_token}"}

        # Step 3: 教师访问受保护资源（搜索学生）
        resp = client.post("/srms/student/search", json={
            "keyword": "", "page": 1, "page_size": 10,
        }, headers=teacher_headers)
        assert resp.status_code == 200

    def test_login_wrong_password(self, client, admin_user):
        """登录密码错误"""
        resp = client.post("/user/login", json={
            "username": "admin", "password": "wrong_password",
        })
        assert resp.status_code == 400
        assert "密码错误" in resp.json()["detail"]

    def test_login_nonexistent_user(self, client):
        """登录不存在的用户"""
        resp = client.post("/user/login", json={
            "username": "ghost_user", "password": "any",
        })
        assert resp.status_code == 400

    def test_login_disabled_user(self, client, db_session):
        """禁用用户无法登录"""
        user = SysUser(
            username="disabled_user", password=hash_password("pass"),
            name="禁用用户", role=2, is_active=False,
        )
        db_session.add(user)
        db_session.commit()
        resp = client.post("/user/login", json={
            "username": "disabled_user", "password": "pass",
        })
        assert resp.status_code == 400
        assert "禁用" in resp.json()["detail"]

    def test_access_without_token(self, client):
        """无 token 访问受保护接口"""
        resp = client.post("/srms/student/search", json={"page": 1, "page_size": 10})
        assert resp.status_code in (401, 403)

    def test_access_with_invalid_token(self, client):
        """无效 token"""
        resp = client.post("/srms/student/search",
                           json={"page": 1, "page_size": 10},
                           headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401


class TestStudentCRUDFlow:
    """学生管理完整 CRUD 流程"""

    def test_create_search_update_delete_student(self, client, auth_headers, db_session):
        """创建→搜索→更新→删除 完整流程"""
        # Step 1: 创建学生
        resp = client.post("/srms/student/save", json={
            "student_no": "FLOW_S001",
            "account": "flow_acc",
            "name": "流程学生",
            "grade": "三年级",
            "class_name": "1班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        student_data = resp.json()
        student_id = student_data["id"]
        assert student_data["name"] == "流程学生"

        # Step 2: 搜索学生
        resp = client.post("/srms/student/search", json={
            "keyword": "流程", "page": 1, "page_size": 10,
        }, headers=auth_headers)
        assert resp.status_code == 200
        search_data = resp.json()
        assert search_data["total"] >= 1
        found = any(s["student_no"] == "FLOW_S001" for s in search_data["items"])
        assert found

        # Step 3: 更新学生
        resp = client.put("/srms/student/save", json={
            "id": student_id,
            "name": "更新后的学生",
            "grade": "四年级",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "更新后的学生"
        assert resp.json()["grade"] == "四年级"

        # Step 4: 删除学生
        resp = client.delete(f"/srms/student/delete?student_id={student_id}",
                             headers=auth_headers)
        assert resp.status_code == 200

        # Step 5: 验证已删除
        s = db_session.query(Student).filter(Student.id == student_id).first()
        assert s is None

    def test_create_duplicate_student_no(self, client, auth_headers, sample_student):
        """创建重复学号失败"""
        resp = client.post("/srms/student/save", json={
            "student_no": sample_student.student_no,
            "name": "重复学号",
        }, headers=auth_headers)
        assert resp.status_code == 400
        assert "已存在" in resp.json()["detail"]


class TestReadingRecordFlow:
    """阅读记录完整流程：创建学生→提交阅读→搜索→批阅→统计"""

    def test_full_reading_flow(self, client, auth_headers, db_session):
        """完整阅读流程"""
        # Step 1: 创建学生
        resp = client.post("/srms/student/save", json={
            "student_no": "READ_S001", "name": "阅读学生",
            "grade": "三年级", "class_name": "1班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        student_id = resp.json()["id"]

        # Step 2: 提交阅读记录
        resp = client.post("/srms/readingreport/save", json={
            "student_id": student_id,
            "book_name": "西游记",
            "report": "很好看的书",
            "score": 85.0,
        }, headers=auth_headers)
        assert resp.status_code == 200
        record_data = resp.json()
        record_id = record_data["id"]
        assert record_data["book_name"] == "西游记"
        assert record_data["student_name"] == "阅读学生"

        # Step 3: 搜索阅读记录
        resp = client.post("/srms/readingreport/search", json={
            "student_id": student_id, "page": 1, "page_size": 10,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

        # Step 4: 标记已读
        resp = client.post(f"/srms/class-reports/mark-read?record_id={record_id}",
                           headers=auth_headers)
        assert resp.status_code == 200

        # Step 5: 验证已读状态
        record = db_session.query(ReadingRecord).filter(ReadingRecord.id == record_id).first()
        assert record.is_read is True

        # Step 6: 查看统计
        resp = client.get("/srms/student/stats", headers=auth_headers)
        assert resp.status_code == 200
        stats = resp.json()
        assert stats["total_students"] >= 1
        assert stats["total_records"] >= 1

    def test_reading_record_validation(self, client, auth_headers, sample_student):
        """阅读记录校验：分数范围、空书名、不存在的学生"""
        # 分数超范围
        resp = client.post("/srms/readingreport/save", json={
            "student_id": sample_student.id,
            "book_name": "测试书", "score": 150,
        }, headers=auth_headers)
        assert resp.status_code == 422  # pydantic validation

        # 不存在的学生
        resp = client.post("/srms/readingreport/save", json={
            "student_id": 99999,
            "book_name": "测试书", "score": 80,
        }, headers=auth_headers)
        assert resp.status_code == 400

    def test_batch_mark_read(self, client, auth_headers, db_session):
        """批量标记已读"""
        # 创建学生和多条记录
        student = Student(student_no="BATCH_READ_S", name="批量学生")
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

        record_ids = []
        for i in range(3):
            r = ReadingRecord(student_id=student.id, book_name=f"书{i}", score=80)
            db_session.add(r)
            db_session.commit()
            db_session.refresh(r)
            record_ids.append(r.id)

        resp = client.post("/srms/class-reports/batch-mark-read",
                           json=record_ids, headers=auth_headers)
        assert resp.status_code == 200
        assert "3" in resp.json()["message"]

        # 验证全部已读
        for rid in record_ids:
            r = db_session.query(ReadingRecord).filter(ReadingRecord.id == rid).first()
            assert r.is_read is True
