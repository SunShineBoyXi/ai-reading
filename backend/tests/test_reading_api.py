"""
阅读记录 API 测试
覆盖: 搜索、创建、更新、删除、班级报告、标记已读、学生聊天
"""
import pytest


class TestReadingRecordSearch:
    """阅读记录搜索"""

    def test_search_all(self, client, auth_headers, sample_record):
        resp = client.post("/srms/readingreport/search", json={
            "page": 1, "page_size": 20
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1

    def test_search_by_student(self, client, auth_headers, sample_record, sample_student):
        resp = client.post("/srms/readingreport/search", json={
            "student_id": sample_student.id
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_by_book(self, client, auth_headers, sample_record):
        resp = client.post("/srms/readingreport/search", json={
            "book_name": "西游记"
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_without_auth(self, client):
        resp = client.post("/srms/readingreport/search", json={})
        assert resp.status_code in (401, 403)


class TestReadingRecordCreate:
    """阅读记录创建"""

    def test_create_success(self, client, auth_headers, sample_student):
        resp = client.post("/srms/readingreport/save", json={
            "student_id": sample_student.id,
            "book_name": "红楼梦",
            "report": "经典名著",
            "score": 90,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["book_name"] == "红楼梦"

    def test_create_invalid_student(self, client, auth_headers):
        resp = client.post("/srms/readingreport/save", json={
            "student_id": 99999,
            "book_name": "测试书",
            "score": 50,
        }, headers=auth_headers)
        assert resp.status_code == 400
        assert "学生不存在" in resp.json()["detail"]

    def test_create_empty_book_name(self, client, auth_headers, sample_student):
        resp = client.post("/srms/readingreport/save", json={
            "student_id": sample_student.id,
            "book_name": "",
            "score": 50,
        }, headers=auth_headers)
        # FastAPI schema 校验 min_length=1
        assert resp.status_code == 422

    def test_create_score_out_of_range(self, client, auth_headers, sample_student):
        resp = client.post("/srms/readingreport/save", json={
            "student_id": sample_student.id,
            "book_name": "测试",
            "score": 150,
        }, headers=auth_headers)
        # schema 校验 le=100
        assert resp.status_code == 422

    def test_create_negative_score(self, client, auth_headers, sample_student):
        resp = client.post("/srms/readingreport/save", json={
            "student_id": sample_student.id,
            "book_name": "测试",
            "score": -10,
        }, headers=auth_headers)
        assert resp.status_code == 422


class TestReadingRecordUpdate:
    """阅读记录更新"""

    def test_update_success(self, client, auth_headers, sample_record):
        resp = client.put("/srms/readingreport/save", json={
            "id": sample_record.id,
            "book_name": "三国演义",
            "score": 95,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["book_name"] == "三国演义"

    def test_update_nonexistent(self, client, auth_headers):
        resp = client.put("/srms/readingreport/save", json={
            "id": 99999, "book_name": "x"
        }, headers=auth_headers)
        assert resp.status_code == 404


class TestReadingRecordDelete:
    """阅读记录删除"""

    def test_delete_success(self, client, auth_headers, sample_record):
        resp = client.delete(f"/srms/readingreport/delete?record_id={sample_record.id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_delete_nonexistent(self, client, auth_headers):
        resp = client.delete("/srms/readingreport/delete?record_id=99999", headers=auth_headers)
        assert resp.status_code == 404


class TestClassReports:
    """班级报告测试"""

    def test_search_class_reports(self, client, auth_headers, sample_record):
        resp = client.post("/srms/class-reports/search?page=1&page_size=20", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_mark_read(self, client, auth_headers, sample_record):
        resp = client.post(f"/srms/class-reports/mark-read?record_id={sample_record.id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_mark_read_nonexistent(self, client, auth_headers):
        resp = client.post("/srms/class-reports/mark-read?record_id=99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_batch_mark_read(self, client, auth_headers, sample_record):
        resp = client.post("/srms/class-reports/batch-mark-read", json=[sample_record.id], headers=auth_headers)
        assert resp.status_code == 200


class TestStudentChat:
    """学生聊天记录测试"""

    def test_add_chat(self, client, sample_student, student_headers):
        resp = client.post("/srms/student-chat/add", json={
            "student_id": sample_student.id,
            "chat_id": "chat-001",
            "title": "测试聊天",
        }, headers=student_headers)
        assert resp.status_code == 200
        assert resp.json()["chat_id"] == "chat-001"

    def test_add_chat_without_auth(self, client):
        resp = client.post("/srms/student-chat/add", json={
            "student_id": 99999,
            "chat_id": "chat-002",
        })
        assert resp.status_code in (401, 403)

    def test_get_chats_by_student(self, client, sample_student, db_session):
        from app.models.student import StudentChat
        chat = StudentChat(student_id=sample_student.id, chat_id="chat-100", title="test")
        db_session.add(chat)
        db_session.commit()
        resp = client.get(f"/srms/student-chat/by-student?student_id={sample_student.id}")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

    def test_get_chats_invalid_student(self, client):
        resp = client.get("/srms/student-chat/by-student?student_id=99999")
        assert resp.status_code == 400

    def test_get_chat_by_id(self, client, sample_student, db_session):
        from app.models.student import StudentChat
        chat = StudentChat(student_id=sample_student.id, chat_id="chat-200", title="test2")
        db_session.add(chat)
        db_session.commit()
        resp = client.get("/srms/student-chat/by-chat?chat_id=chat-200")
        assert resp.status_code == 200

    def test_get_chat_nonexistent(self, client):
        resp = client.get("/srms/student-chat/by-chat?chat_id=nonexistent")
        assert resp.status_code == 404
