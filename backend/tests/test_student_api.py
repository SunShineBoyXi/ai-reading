"""
学生管理 API 测试
覆盖: 搜索、创建、更新、删除、统计、学生登录
"""
import pytest


class TestStudentSearch:
    """学生搜索测试"""

    def test_search_all(self, client, auth_headers, sample_student):
        resp = client.post("/srms/student/search", json={
            "keyword": "", "page": 1, "page_size": 20
        }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    def test_search_by_keyword(self, client, auth_headers, sample_student):
        resp = client.post("/srms/student/search", json={
            "keyword": "测试学生"
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_by_grade(self, client, auth_headers, sample_student):
        resp = client.post("/srms/student/search", json={
            "grades": ["三年级"]
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_no_result(self, client, auth_headers):
        resp = client.post("/srms/student/search", json={
            "keyword": "不存在的学生xyz"
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] == 0

    def test_search_without_auth(self, client):
        resp = client.post("/srms/student/search", json={"keyword": ""})
        assert resp.status_code in (401, 403)


class TestStudentCreate:
    """学生创建测试"""

    def test_create_success(self, client, auth_headers):
        resp = client.post("/srms/student/save", json={
            "student_no": "S20240099",
            "name": "新学生",
            "grade": "四年级",
            "class_name": "1班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "新学生"

    def test_create_duplicate_student_no(self, client, auth_headers, sample_student):
        resp = client.post("/srms/student/save", json={
            "student_no": "S20240001",
            "name": "重复学号",
        }, headers=auth_headers)
        assert resp.status_code == 400
        assert "已存在" in resp.json()["detail"]

    def test_create_without_auth(self, client):
        resp = client.post("/srms/student/save", json={
            "student_no": "S999", "name": "test"
        })
        assert resp.status_code in (401, 403)


class TestStudentUpdate:
    """学生更新测试"""

    def test_update_success(self, client, auth_headers, sample_student):
        resp = client.put("/srms/student/save", json={
            "id": sample_student.id,
            "name": "改名学生",
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["name"] == "改名学生"

    def test_update_nonexistent(self, client, auth_headers):
        resp = client.put("/srms/student/save", json={
            "id": 99999, "name": "x"
        }, headers=auth_headers)
        assert resp.status_code == 404


class TestStudentDelete:
    """学生删除测试"""

    def test_delete_success(self, client, auth_headers, sample_student):
        resp = client.delete(f"/srms/student/delete?student_id={sample_student.id}", headers=auth_headers)
        assert resp.status_code == 200

    def test_delete_nonexistent(self, client, auth_headers):
        resp = client.delete("/srms/student/delete?student_id=99999", headers=auth_headers)
        assert resp.status_code == 404


class TestStudentStats:
    """统计接口测试"""

    def test_stats(self, client, auth_headers, sample_student):
        resp = client.get("/srms/student/stats", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "total_students" in data
        assert data["total_students"] >= 1


class TestStudentLogin:
    """学生登录测试"""

    def test_login_success(self, client, sample_student):
        resp = client.post("/srms/student/login", json={
            "name": "测试学生",
            "student_no": "S20240001",
        })
        assert resp.status_code == 200
        assert resp.json()["id"] == sample_student.id

    def test_login_wrong_name(self, client, sample_student):
        resp = client.post("/srms/student/login", json={
            "name": "错误名字",
            "student_no": "S20240001",
        })
        assert resp.status_code == 400

    def test_login_wrong_no(self, client, sample_student):
        resp = client.post("/srms/student/login", json={
            "name": "测试学生",
            "student_no": "WRONG",
        })
        assert resp.status_code == 400

    def test_login_missing_fields(self, client):
        resp = client.post("/srms/student/login", json={"name": "test"})
        assert resp.status_code == 422
