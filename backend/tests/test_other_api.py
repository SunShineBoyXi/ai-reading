"""
排行榜、文件管理、AI聊天、根路由 测试
"""
import pytest


class TestRootAndHealth:
    """根路由和健康检查"""

    def test_root(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert resp.json()["version"] == "1.0.0"

    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestStudentRanking:
    """学生排行榜"""

    def test_ranking_empty(self, client):
        resp = client.get("/api/student-ranking")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_ranking_with_data(self, client, sample_student, sample_record):
        resp = client.get("/api/student-ranking?limit=10")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        assert data[0]["rank"] == 1

    def test_usage_ranking_empty(self, client):
        resp = client.get("/api/usage-ranking")
        assert resp.status_code == 200

    def test_usage_ranking_with_data(self, client, sample_student, db_session):
        from app.models.student import StudentChat
        chat = StudentChat(student_id=sample_student.id, chat_id="rank-chat-1", title="test")
        db_session.add(chat)
        db_session.commit()
        resp = client.get("/api/usage-ranking?limit=10")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1


class TestReadingStats:
    """阅读统计"""

    def test_reading_by_grade(self, client, sample_record, auth_headers):
        resp = client.get("/api/stats/reading-by-grade", headers=auth_headers)
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)

    def test_book_scores(self, client, sample_record, auth_headers):
        resp = client.get("/api/stats/book-scores?limit=10", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) >= 1
        assert "avg_score" in data[0]


class TestFileUpload:
    """文件管理测试"""

    def test_upload_without_auth(self, client):
        resp = client.post("/api/files/upload")
        assert resp.status_code in (401, 403)

    def test_list_files_without_auth(self, client):
        resp = client.get("/api/files/list")
        assert resp.status_code in (401, 403)

    def test_download_nonexistent(self, client, auth_headers):
        resp = client.get("/api/files/download/nonexistent.pdf", headers=auth_headers)
        assert resp.status_code == 404

    def test_upload_invalid_type(self, client, auth_headers):
        import io
        file_content = io.BytesIO(b"malicious content")
        resp = client.post(
            "/api/files/upload",
            files={"file": ("test.exe", file_content, "application/octet-stream")},
            headers=auth_headers,
        )
        assert resp.status_code == 400
        assert "不支持" in resp.json()["detail"]

    def test_upload_valid_txt(self, client, auth_headers):
        import io
        file_content = io.BytesIO(b"hello world")
        resp = client.post(
            "/api/files/upload",
            files={"file": ("test.txt", file_content, "text/plain")},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["filename"] == "test.txt"
        assert "url" in data


class TestAIChat:
    """AI聊天测试"""

    def test_chat_endpoint(self, client, student_headers):
        resp = client.post("/api/chat", json={
            "message": "你好",
        }, headers=student_headers)
        # 流式响应返回 200
        assert resp.status_code == 200

    def test_tts_endpoint(self, client):
        resp = client.post("/api/tts?text=你好")
        assert resp.status_code == 200


class TestBulkImport:
    """批量导入测试"""

    def test_import_users_without_auth(self, client):
        import io
        resp = client.post("/user/bulk_import", files={
            "file": ("test.xlsx", io.BytesIO(b"fake"), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        })
        assert resp.status_code in (401, 403)

    def test_import_students_without_auth(self, client):
        import io
        resp = client.post("/srms/student/import", files={
            "file": ("test.xlsx", io.BytesIO(b"fake"), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        })
        assert resp.status_code in (401, 403)
