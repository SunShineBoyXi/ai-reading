"""
集成测试 Part 2 - 讨论流程、权限控制、文件管理、API 契约
"""
import io
import pytest
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord, StudentChat
from app.models.discussion import ClassDiscussion, DiscussionMessage
from app.core.security import hash_password, create_access_token


class TestDiscussionFlow:
    """讨论完整流程：创建讨论→验证访问码→发送消息→查看消息→置顶→删除"""

    def test_full_discussion_flow(self, client, auth_headers, db_session, admin_user):
        """完整讨论流程"""
        # Step 1: 创建学生（作为消息发送者）
        student = Student(student_no="DISC_S001", name="讨论学生", account="disc_acc")
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

        # Step 2: 创建讨论
        resp = client.post("/srms/discussions/", json={
            "title": "流程测试讨论",
            "description": "测试描述",
            "grade": "三年级",
            "class_name": "1班",
            "mode": 0,
            "is_public": True,
            "access_code": "1234",
        }, headers=auth_headers)
        assert resp.status_code == 200
        disc_data = resp.json()
        disc_id = disc_data["id"]
        assert disc_data["title"] == "流程测试讨论"
        assert disc_data["creator_name"] == admin_user.name

        # Step 3: 验证访问码
        resp = client.post(f"/srms/discussions/{disc_id}/verify", json={
            "access_code": "1234",
        })
        assert resp.status_code == 200

        # Step 3b: 错误访问码
        resp = client.post(f"/srms/discussions/{disc_id}/verify", json={
            "access_code": "9999",
        })
        assert resp.status_code == 400

        # Step 4: 发送消息
        resp = client.post(
            f"/srms/discussions/{disc_id}/messages?sender_id={student.id}",
            json={"content": "这是一条测试消息", "msg_type": "text"},
        )
        assert resp.status_code == 200
        msg_data = resp.json()
        assert msg_data["content"] == "这是一条测试消息"
        assert msg_data["sender_name"] == "讨论学生"

        # Step 5: 查看消息列表
        resp = client.get(f"/srms/discussions/{disc_id}/messages")
        assert resp.status_code == 200
        messages = resp.json()
        assert len(messages) >= 1

        # Step 6: 置顶讨论
        resp = client.post(f"/srms/discussions/{disc_id}/pin", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["is_pinned"] is True

        # Step 7: 取消置顶
        resp = client.post(f"/srms/discussions/{disc_id}/pin", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["is_pinned"] is False

        # Step 8: 获取讨论详情
        resp = client.get(f"/srms/discussions/{disc_id}")
        assert resp.status_code == 200
        assert resp.json()["message_count"] >= 1

        # Step 9: 更新讨论
        resp = client.put(f"/srms/discussions/{disc_id}", json={
            "title": "更新后的标题",
            "description": "更新后的描述",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["title"] == "更新后的标题"

        # Step 10: 删除讨论
        resp = client.delete(f"/srms/discussions/{disc_id}", headers=auth_headers)
        assert resp.status_code == 200

        # 验证级联删除消息
        msgs = db_session.query(DiscussionMessage).filter(
            DiscussionMessage.discussion_id == disc_id).all()
        assert len(msgs) == 0

    def test_send_empty_message(self, client, auth_headers, db_session):
        """发送空消息被拒绝"""
        student = Student(student_no="EMPTY_MSG_S", name="空消息学生")
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

        disc = ClassDiscussion(title="空消息测试", creator_id=None)
        db_session.add(disc)
        db_session.commit()
        db_session.refresh(disc)

        resp = client.post(
            f"/srms/discussions/{disc.id}/messages?sender_id={student.id}",
            json={"content": "   ", "msg_type": "text"},
        )
        assert resp.status_code == 400

    def test_send_message_nonexistent_sender(self, client, db_session):
        """不存在的发送者"""
        disc = ClassDiscussion(title="发送者测试", creator_id=None)
        db_session.add(disc)
        db_session.commit()
        db_session.refresh(disc)

        resp = client.post(
            f"/srms/discussions/{disc.id}/messages?sender_id=99999",
            json={"content": "test", "msg_type": "text"},
        )
        assert resp.status_code == 400

    def test_discussion_list_with_filters(self, client, auth_headers, db_session):
        """讨论列表筛选"""
        for i in range(3):
            disc = ClassDiscussion(
                title=f"筛选测试{i}", grade="三年级", class_name=f"{i}班",
                creator_id=None,
            )
            db_session.add(disc)
        db_session.commit()

        # 按关键词筛选
        resp = client.get("/srms/discussions/?keyword=筛选测试&page=1&page_size=10")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 3

        # 按年级筛选
        resp = client.get("/srms/discussions/?grade=三年级&page=1&page_size=10")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 3

    def test_discussion_not_found(self, client, auth_headers):
        """访问不存在的讨论"""
        resp = client.get("/srms/discussions/99999")
        assert resp.status_code == 404


class TestPermissionControl:
    """权限控制集成测试"""

    def test_admin_can_manage_all_users(self, client, auth_headers, db_session):
        """超管可以管理所有用户"""
        # 创建管理员
        resp = client.post("/user/register", json={
            "username": "perm_admin", "password": "pass",
            "name": "权限管理员", "role": 1,
        }, headers=auth_headers)
        assert resp.status_code == 200

    def test_manager_cannot_create_superadmin(self, client, db_session):
        """管理员不能创建超管"""
        manager = SysUser(
            username="mgr_perm", password=hash_password("pass"),
            name="管理员", role=1, is_active=True,
        )
        db_session.add(manager)
        db_session.commit()
        db_session.refresh(manager)
        token = create_access_token({"sub": str(manager.id), "role": 1})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/user/register", json={
            "username": "try_superadmin", "password": "pass",
            "name": "尝试超管", "role": 0,
        }, headers=headers)
        assert resp.status_code == 403

    def test_teacher_class_filter(self, client, db_session):
        """教师只能看到自己管理班级的学生"""
        # 创建教师
        teacher = SysUser(
            username="filter_teacher", password=hash_password("pass"),
            name="过滤教师", role=2, is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(teacher)

        # 分配班级
        tc = TeacherClass(
            teacher_id=teacher.id, grade="三年级",
            class_num="1", class_name="1班",
        )
        db_session.add(tc)
        db_session.commit()

        # 创建两个学生：一个在教师班级，一个不在
        s1 = Student(student_no="FILTER_S1", name="班内学生", grade="三年级", class_name="1班")
        s2 = Student(student_no="FILTER_S2", name="班外学生", grade="四年级", class_name="2班")
        db_session.add_all([s1, s2])
        db_session.commit()

        token = create_access_token({"sub": str(teacher.id), "role": 2})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/srms/student/search", json={
            "page": 1, "page_size": 50,
        }, headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        student_nos = [s["student_no"] for s in data["items"]]
        assert "FILTER_S1" in student_nos
        assert "FILTER_S2" not in student_nos

    def test_teacher_no_class_sees_nothing(self, client, db_session):
        """没有分配班级的教师看不到任何学生"""
        teacher = SysUser(
            username="no_class_teacher", password=hash_password("pass"),
            name="无班级教师", role=2, is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(teacher)

        s = Student(student_no="NOCLASS_S", name="某学生", grade="三年级", class_name="1班")
        db_session.add(s)
        db_session.commit()

        token = create_access_token({"sub": str(teacher.id), "role": 2})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post("/srms/student/search", json={
            "page": 1, "page_size": 50,
        }, headers=headers)
        assert resp.status_code == 200
        assert resp.json()["total"] == 0


class TestStudentLoginFlow:
    """学生端登录流程"""

    def test_student_login_success(self, client, sample_student):
        """学生登录成功"""
        resp = client.post("/srms/student/login", json={
            "student_no": sample_student.student_no,
            "name": sample_student.name,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == sample_student.id
        assert data["name"] == sample_student.name

    def test_student_login_wrong_name(self, client, sample_student):
        """学生登录姓名不匹配"""
        resp = client.post("/srms/student/login", json={
            "student_no": sample_student.student_no,
            "name": "错误姓名",
        })
        assert resp.status_code == 400

    def test_student_login_nonexistent(self, client):
        """不存在的学号"""
        resp = client.post("/srms/student/login", json={
            "student_no": "NONEXIST", "name": "不存在",
        })
        assert resp.status_code == 400


class TestChatRecordFlow:
    """聊天记录完整流程"""

    def test_add_and_query_chat(self, client, sample_student, db_session):
        """添加聊天记录→按学生查询→按 chat_id 查询"""
        # 添加
        resp = client.post("/srms/student-chat/add", json={
            "student_id": sample_student.id,
            "chat_id": "flow-chat-001",
            "app_id": "app1",
            "title": "流程聊天",
        })
        assert resp.status_code == 200
        chat_data = resp.json()
        assert chat_data["chat_id"] == "flow-chat-001"

        # 按学生查询
        resp = client.get(f"/srms/student-chat/by-student?student_id={sample_student.id}")
        assert resp.status_code == 200
        chats = resp.json()
        assert len(chats) >= 1

        # 按 app_id 过滤
        resp = client.get(
            f"/srms/student-chat/by-student?student_id={sample_student.id}&app_id=app1")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

        # 按 chat_id 查询
        resp = client.get("/srms/student-chat/by-chat?chat_id=flow-chat-001")
        assert resp.status_code == 200
        assert resp.json()["title"] == "流程聊天"

    def test_chat_nonexistent_student(self, client):
        """不存在的学生添加聊天"""
        resp = client.post("/srms/student-chat/add", json={
            "student_id": 99999, "chat_id": "ghost-chat",
        })
        assert resp.status_code == 400

    def test_chat_not_found(self, client):
        """查询不存在的聊天"""
        resp = client.get("/srms/student-chat/by-chat?chat_id=nonexistent")
        assert resp.status_code == 404


class TestAPIContractConsistency:
    """API 契约一致性测试 - 验证响应格式统一"""

    def test_error_response_format(self, client):
        """所有错误响应都包含 detail 字段"""
        # 401 错误
        resp = client.post("/srms/student/search", json={"page": 1, "page_size": 10})
        assert resp.status_code in (401, 403)
        data = resp.json()
        assert "detail" in data

    def test_page_response_format(self, client, auth_headers):
        """分页响应格式一致：items, total, page, page_size"""
        endpoints = [
            ("/srms/student/search", {"page": 1, "page_size": 10}),
            ("/user/search", {"page": 1, "page_size": 10}),
            ("/srms/readingreport/search", {"page": 1, "page_size": 10}),
        ]
        for url, payload in endpoints:
            resp = client.post(url, json=payload, headers=auth_headers)
            assert resp.status_code == 200, f"{url} failed: {resp.text}"
            data = resp.json()
            assert "items" in data, f"{url} missing 'items'"
            assert "total" in data, f"{url} missing 'total'"
            assert "page" in data, f"{url} missing 'page'"
            assert "page_size" in data, f"{url} missing 'page_size'"
            assert isinstance(data["items"], list)
            assert isinstance(data["total"], int)

    def test_delete_response_format(self, client, auth_headers, db_session):
        """删除操作响应格式一致：{message: "删除成功"}"""
        student = Student(student_no="DEL_CONTRACT", name="契约删除")
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

        resp = client.delete(f"/srms/student/delete?student_id={student.id}",
                             headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "message" in data

    def test_404_response_format(self, client, auth_headers):
        """404 响应格式一致"""
        endpoints_404 = [
            ("GET", "/srms/discussions/99999"),
            ("DELETE", "/srms/student/delete?student_id=99999"),
            ("DELETE", "/srms/readingreport/delete?record_id=99999"),
        ]
        for method, url in endpoints_404:
            if method == "GET":
                resp = client.get(url, headers=auth_headers)
            else:
                resp = client.delete(url, headers=auth_headers)
            assert resp.status_code == 404, f"{method} {url} expected 404"
            assert "detail" in resp.json()

    def test_ranking_response_format(self, client):
        """排行榜响应格式"""
        resp = client.get("/api/student-ranking")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        if data:
            item = data[0]
            assert "rank" in item
            assert "name" in item
            assert "record_count" in item
