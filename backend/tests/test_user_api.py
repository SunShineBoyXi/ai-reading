"""
用户管理 API 测试
覆盖: 登录、注册、搜索、更新、删除、教师班级管理
"""
import pytest


class TestLogin:
    """登录接口测试"""

    def test_login_success(self, client, admin_user):
        resp = client.post("/user/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["name"] == "超级管理员"
        assert data["role"] == 0

    def test_login_wrong_password(self, client, admin_user):
        resp = client.post("/user/login", json={"username": "admin", "password": "wrong"})
        assert resp.status_code == 400
        assert "密码错误" in resp.json()["detail"]

    def test_login_nonexistent_user(self, client):
        resp = client.post("/user/login", json={"username": "nobody", "password": "123"})
        assert resp.status_code == 400

    def test_login_disabled_user(self, client, db_session, admin_user):
        admin_user.is_active = False
        db_session.commit()
        resp = client.post("/user/login", json={"username": "admin", "password": "admin123"})
        assert resp.status_code == 400
        assert "禁用" in resp.json()["detail"]

    def test_login_missing_fields(self, client):
        resp = client.post("/user/login", json={"username": "admin"})
        assert resp.status_code == 422

    def test_login_empty_body(self, client):
        resp = client.post("/user/login", json={})
        assert resp.status_code == 422


class TestRegister:
    """注册接口测试"""

    def test_register_success(self, client, auth_headers):
        resp = client.post("/user/register", json={
            "username": "newteacher",
            "password": "pass123",
            "name": "新教师",
            "role": 2,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["username"] == "newteacher"

    def test_register_duplicate_username(self, client, auth_headers, admin_user):
        resp = client.post("/user/register", json={
            "username": "admin",
            "password": "pass123",
            "name": "重复用户",
            "role": 2,
        }, headers=auth_headers)
        assert resp.status_code == 400
        assert "已存在" in resp.json()["detail"]

    def test_register_without_auth(self, client):
        resp = client.post("/user/register", json={
            "username": "test", "password": "123", "name": "test", "role": 2,
        })
        assert resp.status_code in (401, 403)

    def test_register_admin_restricts_role(self, client, db_session, teacher_headers):
        """教师不能注册用户（权限不足）"""
        resp = client.post("/user/register", json={
            "username": "hack", "password": "123", "name": "hack", "role": 2,
        }, headers=teacher_headers)
        assert resp.status_code in (401, 403)


class TestUserSearch:
    """用户搜索测试"""

    def test_search_all(self, client, auth_headers, admin_user):
        resp = client.post("/user/search", json={"keyword": "", "page": 1, "page_size": 20}, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert data["total"] >= 1

    def test_search_by_keyword(self, client, auth_headers, admin_user):
        resp = client.post("/user/search", json={"keyword": "超级"}, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_without_auth(self, client):
        resp = client.post("/user/search", json={"keyword": ""})
        assert resp.status_code in (401, 403)


class TestUserSave:
    """用户更新测试"""

    def test_update_user_name(self, client, auth_headers, admin_user):
        resp = client.post("/user/save", json={
            "id": admin_user.id, "name": "新名字"
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "新名字"

    def test_update_nonexistent_user(self, client, auth_headers):
        resp = client.post("/user/save", json={"id": 99999, "name": "x"}, headers=auth_headers)
        assert resp.status_code == 404


class TestUserDelete:
    """用户删除测试"""

    def test_delete_user(self, client, auth_headers, teacher_user):
        resp = client.delete(f"/user/action?user_id={teacher_user.id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_delete_nonexistent(self, client, auth_headers):
        resp = client.delete("/user/action?user_id=99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_without_auth(self, client):
        resp = client.delete("/user/action?user_id=1")
        assert resp.status_code in (401, 403)


class TestTeacherClass:
    """教师班级管理测试"""

    def test_add_teacher_class(self, client, auth_headers, teacher_user):
        resp = client.post("/user/teacher_class", json={
            "teacher_id": teacher_user.id,
            "grade": "三年级",
            "class_num": "5",
            "class_name": "三年级5班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["class_name"] == "三年级5班"

    def test_get_teacher_classes(self, client, auth_headers, teacher_user):
        resp = client.get(f"/user/teacher_class?teacher_id={teacher_user.id}", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_delete_teacher_class_nonexistent(self, client, auth_headers):
        resp = client.delete("/user/teacher_class?class_id=99999", headers=auth_headers)
        assert resp.status_code == 404
