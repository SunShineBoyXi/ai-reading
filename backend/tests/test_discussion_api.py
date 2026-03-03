"""
讨论模块 API 测试
覆盖: 列表、创建、获取、更新、删除、置顶、访问码、消息、AI总结
"""
import pytest


class TestDiscussionList:
    """讨论列表"""

    def test_list_empty(self, client):
        resp = client.get("/srms/discussions/")
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_list_with_data(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="测试讨论", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.get("/srms/discussions/")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_list_filter_keyword(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="关于西游记的讨论", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.get("/srms/discussions/?keyword=西游记")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_list_filter_grade(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="年级讨论", grade="三年级", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.get("/srms/discussions/?grade=三年级")
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1


class TestDiscussionCreate:
    """创建讨论"""

    def test_create_success(self, client, auth_headers):
        resp = client.post("/srms/discussions/", json={
            "title": "新讨论",
            "description": "讨论描述",
            "grade": "三年级",
            "class_name": "5班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "新讨论"
        assert data["creator_name"] == "超级管理员"

    def test_create_without_auth(self, client):
        resp = client.post("/srms/discussions/", json={"title": "test"})
        assert resp.status_code in (401, 403)

    def test_create_debate_mode(self, client, auth_headers):
        resp = client.post("/srms/discussions/", json={
            "title": "辩论讨论",
            "mode": 1,
            "is_public": False,
            "access_code": "1234",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["mode"] == 1


class TestDiscussionGetUpdateDelete:
    """获取/更新/删除讨论"""

    def test_get_success(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="获取测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.get(f"/srms/discussions/{d.id}")
        assert resp.status_code == 200
        assert resp.json()["title"] == "获取测试"

    def test_get_nonexistent(self, client):
        resp = client.get("/srms/discussions/99999")
        assert resp.status_code == 404

    def test_update_success(self, client, auth_headers, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="原标题", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.put(f"/srms/discussions/{d.id}", json={
            "title": "新标题", "description": "新描述"
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["title"] == "新标题"

    def test_update_nonexistent(self, client, auth_headers):
        resp = client.put("/srms/discussions/99999", json={
            "title": "x"
        }, headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_success(self, client, auth_headers, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="删除测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.delete(f"/srms/discussions/{d.id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_delete_nonexistent(self, client, auth_headers):
        resp = client.delete("/srms/discussions/99999", headers=auth_headers)
        assert resp.status_code == 404


class TestDiscussionPin:
    """置顶测试"""

    def test_toggle_pin(self, client, auth_headers, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="置顶测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(f"/srms/discussions/{d.id}/pin", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["is_pinned"] is True
        # 再次切换
        resp2 = client.post(f"/srms/discussions/{d.id}/pin", headers=auth_headers)
        assert resp2.json()["is_pinned"] is False

    def test_pin_nonexistent(self, client, auth_headers):
        resp = client.post("/srms/discussions/99999/pin", headers=auth_headers)
        assert resp.status_code == 404


class TestAccessCode:
    """访问码验证"""

    def test_verify_success(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="私密讨论", access_code="1234", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(f"/srms/discussions/{d.id}/verify", json={"access_code": "1234"})
        assert resp.status_code == 200

    def test_verify_wrong_code(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="私密讨论2", access_code="5678", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(f"/srms/discussions/{d.id}/verify", json={"access_code": "0000"})
        assert resp.status_code == 400

    def test_verify_nonexistent(self, client):
        resp = client.post("/srms/discussions/99999/verify", json={"access_code": "1234"})
        assert resp.status_code == 404


class TestDiscussionMessages:
    """讨论消息测试"""

    def test_send_message(self, client, db_session, admin_user, sample_student, student_headers):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="消息测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(
            f"/srms/discussions/{d.id}/messages",
            json={"content": "你好", "msg_type": "text"},
            headers=student_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["content"] == "你好"

    def test_send_empty_message(self, client, db_session, admin_user, sample_student, student_headers):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="空消息测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(
            f"/srms/discussions/{d.id}/messages",
            json={"content": "   "},
            headers=student_headers,
        )
        assert resp.status_code == 400

    def test_send_without_auth(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="无鉴权发送", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(
            f"/srms/discussions/{d.id}/messages",
            json={"content": "test"},
        )
        assert resp.status_code in (401, 403)

    def test_list_messages(self, client, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="列表消息", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.get(f"/srms/discussions/{d.id}/messages")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)


class TestSummarize:
    """AI总结测试"""

    def test_summarize(self, client, auth_headers, db_session, admin_user):
        from app.models.discussion import ClassDiscussion
        d = ClassDiscussion(title="总结测试", creator_id=admin_user.id)
        db_session.add(d)
        db_session.commit()
        resp = client.post(f"/srms/discussions/{d.id}/summarize", headers=auth_headers)
        assert resp.status_code == 200

    def test_summarize_nonexistent(self, client, auth_headers):
        resp = client.post("/srms/discussions/99999/summarize", headers=auth_headers)
        assert resp.status_code == 404
