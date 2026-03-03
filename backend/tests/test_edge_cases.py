"""
边界测试 - 覆盖所有未覆盖的代码分支
目标模块:
  - ai_chat.py:17-18,42-44 — SSE 流式响应
  - reading.py:28-34,124-130 — 教师角色班级过滤分支
  - security.py:45,48 — token 解码异常分支
  - user.py:64,90,110 — 用户操作边界情况
"""
import json
import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi.testclient import TestClient

from app.core.security import (
    hash_password, create_access_token, decode_token,
)
from app.models.user import SysUser, TeacherClass
from app.models.student import Student, ReadingRecord


# =============================================
# security.py — token 解码异常分支 (line 45, 48)
# =============================================

class TestSecurityEdgeCases:
    """security.py 未覆盖分支"""

    def test_decode_token_invalid_token(self):
        """无效 token 应抛出 401"""
        with pytest.raises(Exception) as exc_info:
            decode_token("this.is.not.a.valid.jwt.token")
        assert exc_info.value.status_code == 401
        assert "无效的token" in str(exc_info.value.detail)

    def test_decode_token_expired_token(self):
        """过期 token 应抛出 401"""
        from datetime import timedelta
        token = create_access_token(
            {"sub": "1", "role": 0},
            expires_delta=timedelta(seconds=-1),
        )
        with pytest.raises(Exception) as exc_info:
            decode_token(token)
        assert exc_info.value.status_code == 401

    def test_decode_token_tampered_token(self):
        """篡改 token 应抛出 401"""
        token = create_access_token({"sub": "1", "role": 0})
        # 篡改 payload 部分
        parts = token.split(".")
        parts[1] = parts[1] + "tampered"
        tampered = ".".join(parts)
        with pytest.raises(Exception) as exc_info:
            decode_token(tampered)
        assert exc_info.value.status_code == 401

    def test_decode_token_empty_string(self):
        """空字符串 token 应抛出 401"""
        with pytest.raises(Exception) as exc_info:
            decode_token("")
        assert exc_info.value.status_code == 401

    def test_get_current_user_no_sub_in_token(self, client, db_session):
        """token 中没有 sub 字段 — security.py:45"""
        token = create_access_token({"role": 0})  # 没有 sub
        resp = client.get(
            "/user/teacher_class?teacher_id=1",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 401
        assert "无效的token" in resp.json()["detail"]

    def test_get_current_user_user_not_found(self, client, db_session):
        """token 中 sub 指向不存在的用户 — security.py:48"""
        token = create_access_token({"sub": "99999", "role": 0})
        resp = client.get(
            "/user/teacher_class?teacher_id=1",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 401
        assert "用户不存在或已禁用" in resp.json()["detail"]

    def test_get_current_user_inactive_user(self, client, db_session):
        """已禁用用户的 token — security.py:48"""
        user = SysUser(
            username="inactive_user",
            password=hash_password("pass123"),
            name="禁用用户",
            role=2,
            is_active=False,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        token = create_access_token({"sub": str(user.id), "role": user.role})
        resp = client.get(
            "/user/teacher_class?teacher_id=1",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 401
        assert "用户不存在或已禁用" in resp.json()["detail"]


# =============================================
# user.py — 用户操作边界情况 (line 64, 90, 110)
# =============================================

class TestUserEdgeCases:
    """user.py 未覆盖分支"""

    def test_save_user_not_found(self, client, auth_headers, db_session, admin_user):
        """更新不存在的用户 — user.py:90"""
        resp = client.post(
            "/user/save",
            json={"id": 99999, "name": "新名字"},
            headers=auth_headers,
        )
        assert resp.status_code == 404
        assert "用户不存在" in resp.json()["detail"]

    def test_save_user_manager_cannot_edit_admin(
        self, client, db_session
    ):
        """管理员不能编辑超管/管理员 — user.py:93 (role==1 editing role 0)"""
        # 创建超管
        superadmin = SysUser(
            username="superadmin",
            password=hash_password("pass"),
            name="超管",
            role=0,
            is_active=True,
        )
        db_session.add(superadmin)
        db_session.commit()
        db_session.refresh(superadmin)

        # 创建管理员
        manager = SysUser(
            username="manager1",
            password=hash_password("pass"),
            name="管理员",
            role=1,
            is_active=True,
        )
        db_session.add(manager)
        db_session.commit()
        db_session.refresh(manager)

        manager_token = create_access_token({"sub": str(manager.id), "role": 1})
        headers = {"Authorization": f"Bearer {manager_token}"}

        # 管理员尝试编辑超管
        resp = client.post(
            "/user/save",
            json={"id": superadmin.id, "name": "被修改"},
            headers=headers,
        )
        assert resp.status_code == 403
        assert "权限不足" in resp.json()["detail"]

    def test_delete_user_not_found(self, client, auth_headers, db_session, admin_user):
        """删除不存在的用户 — user.py:110"""
        resp = client.delete(
            "/user/action?user_id=99999",
            headers=auth_headers,
        )
        assert resp.status_code == 404
        assert "用户不存在" in resp.json()["detail"]

    def test_delete_user_manager_cannot_delete_admin(self, client, db_session):
        """管理员不能删除超管/管理员 — user.py:112"""
        superadmin = SysUser(
            username="superadmin2",
            password=hash_password("pass"),
            name="超管2",
            role=0,
            is_active=True,
        )
        db_session.add(superadmin)
        db_session.commit()
        db_session.refresh(superadmin)

        manager = SysUser(
            username="manager2",
            password=hash_password("pass"),
            name="管理员2",
            role=1,
            is_active=True,
        )
        db_session.add(manager)
        db_session.commit()
        db_session.refresh(manager)

        manager_token = create_access_token({"sub": str(manager.id), "role": 1})
        headers = {"Authorization": f"Bearer {manager_token}"}

        resp = client.delete(
            f"/user/action?user_id={superadmin.id}",
            headers=headers,
        )
        assert resp.status_code == 403

    def test_login_inactive_user(self, client, db_session):
        """禁用用户登录 — user.py:24"""
        user = SysUser(
            username="disabled_user",
            password=hash_password("pass123"),
            name="禁用",
            role=2,
            is_active=False,
        )
        db_session.add(user)
        db_session.commit()

        resp = client.post(
            "/user/login",
            json={"username": "disabled_user", "password": "pass123"},
        )
        assert resp.status_code == 400
        assert "账号已禁用" in resp.json()["detail"]

    def test_login_wrong_password(self, client, db_session):
        """密码错误"""
        user = SysUser(
            username="testlogin",
            password=hash_password("correct"),
            name="测试",
            role=2,
            is_active=True,
        )
        db_session.add(user)
        db_session.commit()

        resp = client.post(
            "/user/login",
            json={"username": "testlogin", "password": "wrong"},
        )
        assert resp.status_code == 400
        assert "账号或密码错误" in resp.json()["detail"]

    def test_login_nonexistent_user(self, client, db_session):
        """不存在的用户登录"""
        resp = client.post(
            "/user/login",
            json={"username": "ghost", "password": "pass"},
        )
        assert resp.status_code == 400

    def test_register_duplicate_username(self, client, auth_headers, db_session, admin_user):
        """注册重复用户名 — user.py:64 附近"""
        client.post(
            "/user/register",
            json={"username": "dup_user", "password": "pass", "name": "A", "role": 2},
            headers=auth_headers,
        )
        resp = client.post(
            "/user/register",
            json={"username": "dup_user", "password": "pass", "name": "B", "role": 2},
            headers=auth_headers,
        )
        assert resp.status_code == 400
        assert "用户名已存在" in resp.json()["detail"]

    def test_search_users_manager_filter(self, client, db_session):
        """管理员搜索只能看教师和家长 — user.py:64"""
        # 创建超管
        superadmin = SysUser(
            username="sa_search", password=hash_password("p"),
            name="超管", role=0, is_active=True,
        )
        db_session.add(superadmin)
        # 创建管理员
        manager = SysUser(
            username="mgr_search", password=hash_password("p"),
            name="管理员", role=1, is_active=True,
        )
        db_session.add(manager)
        # 创建教师
        teacher = SysUser(
            username="tch_search", password=hash_password("p"),
            name="教师", role=2, is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(manager)

        token = create_access_token({"sub": str(manager.id), "role": 1})
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post(
            "/user/search",
            json={"keyword": "", "page": 1, "page_size": 50},
            headers=headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        # 管理员只能看到 role 2 和 3
        for item in data["items"]:
            assert item["role"] in [2, 3]

    def test_save_user_update_password(self, client, auth_headers, db_session, admin_user):
        """更新用户密码 — user.py save 中 password hash 分支"""
        teacher = SysUser(
            username="pwd_test", password=hash_password("old"),
            name="密码测试", role=2, is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(teacher)

        resp = client.post(
            "/user/save",
            json={"id": teacher.id, "password": "newpassword"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        # 验证新密码可以登录
        resp2 = client.post(
            "/user/login",
            json={"username": "pwd_test", "password": "newpassword"},
        )
        assert resp2.status_code == 200


# =============================================
# reading.py — 教师角色班级过滤分支 (line 28-34, 124-130)
# =============================================

class TestReadingTeacherFilter:
    """reading.py 教师班级过滤分支"""

    def _setup_teacher_with_classes(self, db_session):
        """创建教师 + 关联班级 + 学生 + 阅读记录"""
        # 教师
        teacher = SysUser(
            username="filter_teacher",
            password=hash_password("pass"),
            name="过滤教师",
            role=2,
            is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(teacher)

        # 关联班级: 三年级5班
        # reading.py 用 Student.grade == c.grade AND Student.class_name == c.class_name
        # 所以 TeacherClass.class_name 要和 Student.class_name 一致
        tc = TeacherClass(
            teacher_id=teacher.id,
            grade="三年级",
            class_num="5",
            class_name="5班",
        )
        db_session.add(tc)

        # 学生A: 三年级5班（教师能看到）
        student_a = Student(
            student_no="FILTER001", account="fa",
            name="班内学生", grade="三年级", class_name="5班",
        )
        db_session.add(student_a)
        # 学生B: 四年级1班（教师看不到）
        student_b = Student(
            student_no="FILTER002", account="fb",
            name="班外学生", grade="四年级", class_name="1班",
        )
        db_session.add(student_b)
        db_session.commit()
        db_session.refresh(student_a)
        db_session.refresh(student_b)

        # 阅读记录
        rec_a = ReadingRecord(
            student_id=student_a.id, book_name="班内书", report="好", score=90,
        )
        rec_b = ReadingRecord(
            student_id=student_b.id, book_name="班外书", report="好", score=80,
        )
        db_session.add_all([rec_a, rec_b])
        db_session.commit()

        token = create_access_token({"sub": str(teacher.id), "role": 2})
        return teacher, token, student_a, student_b

    def test_teacher_search_records_filtered_by_class(self, client, db_session):
        """教师搜索阅读记录只能看到自己班级 — reading.py:28-34"""
        teacher, token, stu_a, stu_b = self._setup_teacher_with_classes(db_session)
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post(
            "/srms/readingreport/search",
            json={"page": 1, "page_size": 50},
            headers=headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        # 只能看到班内学生的记录
        student_ids = [item["student_id"] for item in data["items"]]
        assert stu_a.id in student_ids
        assert stu_b.id not in student_ids

    def test_teacher_class_reports_filtered_by_class(self, client, db_session):
        """教师班级报告只能看到自己班级 — reading.py:124-130"""
        teacher, token, stu_a, stu_b = self._setup_teacher_with_classes(db_session)
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post(
            "/srms/class-reports/search",
            headers=headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        student_ids = [item["student_id"] for item in data["items"]]
        assert stu_a.id in student_ids
        assert stu_b.id not in student_ids

    def test_teacher_no_classes_sees_nothing(self, client, db_session):
        """教师没有关联班级时看不到任何记录 — reading.py:33 filter(False)"""
        teacher = SysUser(
            username="no_class_teacher",
            password=hash_password("pass"),
            name="无班级教师",
            role=2,
            is_active=True,
        )
        db_session.add(teacher)
        db_session.commit()
        db_session.refresh(teacher)

        # 创建一些学生和记录
        stu = Student(
            student_no="NC001", account="nc",
            name="某学生", grade="三年级", class_name="5班",
        )
        db_session.add(stu)
        db_session.commit()
        db_session.refresh(stu)
        rec = ReadingRecord(
            student_id=stu.id, book_name="书", report="", score=50,
        )
        db_session.add(rec)
        db_session.commit()

        token = create_access_token({"sub": str(teacher.id), "role": 2})
        headers = {"Authorization": f"Bearer {token}"}

        # 搜索阅读记录
        resp = client.post(
            "/srms/readingreport/search",
            json={"page": 1, "page_size": 50},
            headers=headers,
        )
        assert resp.status_code == 200
        assert resp.json()["total"] == 0
        assert resp.json()["items"] == []

        # 班级报告
        resp2 = client.post(
            "/srms/class-reports/search",
            headers=headers,
        )
        assert resp2.status_code == 200
        assert resp2.json()["total"] == 0

    def test_teacher_class_reports_with_grade_filter(self, client, db_session):
        """教师班级报告带年级筛选"""
        teacher, token, stu_a, stu_b = self._setup_teacher_with_classes(db_session)
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post(
            "/srms/class-reports/search?grade=三年级",
            headers=headers,
        )
        assert resp.status_code == 200

    def test_teacher_class_reports_with_is_read_filter(self, client, db_session):
        """教师班级报告带已读筛选"""
        teacher, token, stu_a, stu_b = self._setup_teacher_with_classes(db_session)
        headers = {"Authorization": f"Bearer {token}"}

        resp = client.post(
            "/srms/class-reports/search?is_read=false",
            headers=headers,
        )
        assert resp.status_code == 200


# =============================================
# ai_chat.py — SSE 流式响应 (line 17-18, 42-44)
# =============================================

class TestAIChatSSE:
    """ai_chat.py SSE 流式响应测试"""

    def test_chat_no_api_key(self, client, db_session):
        """AI API Key 未配置 — ai_chat.py:17-18"""
        with patch("app.api.ai_chat.settings") as mock_settings:
            mock_settings.AI_API_KEY = ""
            mock_settings.AI_MODEL = "test-model"
            mock_settings.AI_API_BASE = "https://api.test.com"

            resp = client.post(
                "/api/chat",
                json={"message": "你好", "app_id": "test"},
            )
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("text/event-stream")
            content = resp.text
            assert "AI API Key 未配置" in content

    def test_chat_successful_stream(self, client, db_session):
        """正常 SSE 流式返回 — ai_chat.py:30-40"""
        mock_lines = [
            b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n',
            b'data: {"choices":[{"delta":{"content":" World"}}]}\n',
            b'data: [DONE]\n',
        ]

        mock_resp = AsyncMock()
        mock_resp.content.__aiter__ = lambda self: self
        mock_resp.content.__anext__ = AsyncMock(side_effect=StopAsyncIteration)

        async def mock_aiter():
            for line in mock_lines:
                yield line

        mock_resp.content = mock_aiter()

        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=False)
        mock_session.post = MagicMock(return_value=AsyncMock(
            __aenter__=AsyncMock(return_value=mock_resp),
            __aexit__=AsyncMock(return_value=False),
        ))

        with patch("app.api.ai_chat.settings") as mock_settings:
            mock_settings.AI_API_KEY = "test-key"
            mock_settings.AI_MODEL = "test-model"
            mock_settings.AI_API_BASE = "https://api.test.com"

            with patch("app.api.ai_chat.aiohttp.ClientSession", return_value=mock_session):
                resp = client.post(
                    "/api/chat",
                    json={"message": "你好", "app_id": "test"},
                )
                assert resp.status_code == 200
                assert "text/event-stream" in resp.headers["content-type"]

    def test_chat_api_exception(self, client, db_session):
        """AI API 调用异常 — ai_chat.py:42-44"""
        with patch("app.api.ai_chat.settings") as mock_settings:
            mock_settings.AI_API_KEY = "test-key"
            mock_settings.AI_MODEL = "test-model"
            mock_settings.AI_API_BASE = "https://api.test.com"

            with patch(
                "app.api.ai_chat.aiohttp.ClientSession",
                side_effect=Exception("Connection timeout"),
            ):
                resp = client.post(
                    "/api/chat",
                    json={"message": "你好", "app_id": "test"},
                )
                assert resp.status_code == 200
                content = resp.text
                assert "Connection timeout" in content

    def test_chat_with_chat_id(self, client, db_session):
        """带 chat_id 的请求"""
        with patch("app.api.ai_chat.settings") as mock_settings:
            mock_settings.AI_API_KEY = ""
            resp = client.post(
                "/api/chat",
                json={"message": "测试", "chat_id": "my-chat-123", "app_id": "app1"},
            )
            assert resp.status_code == 200
            assert resp.headers.get("x-chat-id") == "my-chat-123"

    def test_chat_auto_generate_chat_id(self, client, db_session):
        """不带 chat_id 时自动生成"""
        with patch("app.api.ai_chat.settings") as mock_settings:
            mock_settings.AI_API_KEY = ""
            resp = client.post(
                "/api/chat",
                json={"message": "测试", "app_id": "app1"},
            )
            assert resp.status_code == 200
            chat_id = resp.headers.get("x-chat-id")
            assert chat_id is not None
            assert len(chat_id) > 0

    def test_tts_endpoint(self, client, db_session):
        """TTS 预留接口"""
        resp = client.post("/api/tts?text=你好&voice=zh-CN-XiaoxiaoNeural")
        assert resp.status_code == 200
        assert "TTS 接口待接入" in resp.json()["message"]


# =============================================
# 教师班级管理 API 边界测试
# =============================================

class TestTeacherClassEdgeCases:
    """教师班级管理边界"""

    def test_delete_teacher_class_not_found(self, client, auth_headers, db_session, admin_user):
        """删除不存在的教师班级"""
        resp = client.delete(
            "/user/teacher_class?class_id=99999",
            headers=auth_headers,
        )
        assert resp.status_code == 404
        assert "记录不存在" in resp.json()["detail"]

    def test_get_teacher_classes(self, client, auth_headers, db_session, admin_user):
        """获取教师班级列表"""
        resp = client.get(
            f"/user/teacher_class?teacher_id={admin_user.id}",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_add_and_delete_teacher_class(self, client, auth_headers, db_session, admin_user):
        """添加并删除教师班级"""
        # 添加
        resp = client.post(
            "/user/teacher_class",
            json={
                "teacher_id": admin_user.id,
                "grade": "三年级",
                "class_num": "1",
                "class_name": "三年级1班",
                "is_primary": True,
            },
            headers=auth_headers,
        )
        assert resp.status_code == 200
        tc_id = resp.json()["id"]

        # 删除
        resp2 = client.delete(
            f"/user/teacher_class?class_id={tc_id}",
            headers=auth_headers,
        )
        assert resp2.status_code == 200
        assert "删除成功" in resp2.json()["message"]
