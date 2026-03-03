"""
补充测试 - 文件管理、安全模块、数据库模块
目标：提升 files.py / database.py / security.py 覆盖率
"""
import io
import os
import pytest
from unittest.mock import patch, MagicMock
from app.core.security import (
    hash_password, verify_password, create_access_token,
    decode_token,
)
from app.core.config import settings
from app.models.user import SysUser
from app.models.student import Student, ReadingRecord


# ============ 安全模块补充测试 ============

class TestSecurityModule:
    """security.py 补充测试"""

    def test_hash_and_verify_password(self):
        """密码哈希与验证"""
        hashed = hash_password("test_password")
        assert hashed != "test_password"
        assert verify_password("test_password", hashed)
        assert not verify_password("wrong_password", hashed)

    def test_create_and_decode_token(self):
        """创建和解码 token"""
        token = create_access_token({"sub": "123", "role": 0})
        payload = decode_token(token)
        assert payload["sub"] == "123"
        assert payload["role"] == 0
        assert "exp" in payload

    def test_decode_invalid_token(self):
        """解码无效 token"""
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            decode_token("invalid.token.string")
        assert exc_info.value.status_code == 401

    def test_decode_expired_token(self):
        """解码过期 token"""
        from datetime import timedelta
        from fastapi import HTTPException
        token = create_access_token(
            {"sub": "123", "role": 0},
            expires_delta=timedelta(seconds=-1),
        )
        with pytest.raises(HTTPException) as exc_info:
            decode_token(token)
        assert exc_info.value.status_code == 401

    def test_token_with_custom_expiry(self):
        """自定义过期时间"""
        from datetime import timedelta
        token = create_access_token(
            {"sub": "456", "role": 2},
            expires_delta=timedelta(hours=1),
        )
        payload = decode_token(token)
        assert payload["sub"] == "456"


# ============ 文件管理补充测试 ============

class TestFileManagement:
    """files.py 补充测试 - 提升覆盖率"""

    def test_upload_pdf(self, client, auth_headers):
        """上传 PDF 文件"""
        content = b"%PDF-1.4 fake pdf content"
        resp = client.post("/api/files/upload",
                           files={"file": ("test.pdf", io.BytesIO(content), "application/pdf")},
                           headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["filename"] == "test.pdf"
        assert data["size"] == len(content)
        assert "/api/files/download/" in data["url"]

    def test_upload_docx(self, client, auth_headers):
        """上传 docx 文件"""
        content = b"fake docx content"
        resp = client.post("/api/files/upload",
                           files={"file": ("doc.docx", io.BytesIO(content), "application/octet-stream")},
                           headers=auth_headers)
        assert resp.status_code == 200

    def test_upload_xlsx(self, client, auth_headers):
        """上传 xlsx 文件"""
        content = b"fake xlsx content"
        resp = client.post("/api/files/upload",
                           files={"file": ("data.xlsx", io.BytesIO(content), "application/octet-stream")},
                           headers=auth_headers)
        assert resp.status_code == 200

    def test_upload_unsupported_type(self, client, auth_headers):
        """上传不支持的文件类型"""
        for ext in [".py", ".sh", ".bat", ".js"]:
            resp = client.post("/api/files/upload",
                               files={"file": (f"test{ext}", io.BytesIO(b"x"), "application/octet-stream")},
                               headers=auth_headers)
            assert resp.status_code == 400
            assert "不支持" in resp.json()["detail"]

    def test_upload_oversized_file(self, client, auth_headers):
        """上传超过大小限制的文件"""
        big_content = b"x" * (settings.MAX_FILE_SIZE + 1)
        resp = client.post("/api/files/upload",
                           files={"file": ("big.txt", io.BytesIO(big_content), "text/plain")},
                           headers=auth_headers)
        assert resp.status_code == 400
        assert "10MB" in resp.json()["detail"]

    def test_list_files(self, client, auth_headers):
        """列出文件"""
        # 先上传一个文件
        client.post("/api/files/upload",
                    files={"file": ("list_test.txt", io.BytesIO(b"hello"), "text/plain")},
                    headers=auth_headers)
        resp = client.get("/api/files/list", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)

    def test_list_files_empty_dir(self, client, auth_headers):
        """上传目录不存在时返回空列表"""
        with patch.object(settings, 'UPLOAD_DIR', '/tmp/nonexistent_dir_test_xyz'):
            resp = client.get("/api/files/list", headers=auth_headers)
            assert resp.status_code == 200

    def test_download_file_success(self, client, auth_headers):
        """上传后下载文件"""
        content = b"download test content"
        upload_resp = client.post("/api/files/upload",
                                  files={"file": ("dl_test.txt", io.BytesIO(content), "text/plain")},
                                  headers=auth_headers)
        assert upload_resp.status_code == 200
        url = upload_resp.json()["url"]
        dl_resp = client.get(url, headers=auth_headers)
        assert dl_resp.status_code == 200
        assert dl_resp.content == content

    def test_download_nonexistent_file(self, client, auth_headers):
        """下载不存在的文件"""
        resp = client.get("/api/files/download/nonexistent_file.pdf",
                          headers=auth_headers)
        assert resp.status_code == 404

    def test_download_path_traversal(self, client, auth_headers):
        """路径遍历攻击防护"""
        resp = client.get("/api/files/download/../../etc/passwd",
                          headers=auth_headers)
        assert resp.status_code in (400, 404)


# ============ 阅读记录补充测试 ============

class TestReadingRecordEdgeCases:
    """阅读记录边界测试"""

    def test_update_nonexistent_record(self, client, auth_headers):
        """更新不存在的记录"""
        resp = client.put("/srms/readingreport/save", json={
            "id": 99999, "book_name": "不存在",
        }, headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_nonexistent_record(self, client, auth_headers):
        """删除不存在的记录"""
        resp = client.delete("/srms/readingreport/delete?record_id=99999",
                             headers=auth_headers)
        assert resp.status_code == 404

    def test_mark_read_nonexistent(self, client, auth_headers):
        """标记不存在的记录为已读"""
        resp = client.post("/srms/class-reports/mark-read?record_id=99999",
                           headers=auth_headers)
        assert resp.status_code == 404

    def test_search_records_by_book_name(self, client, auth_headers, sample_student, db_session):
        """按书名搜索阅读记录"""
        r = ReadingRecord(student_id=sample_student.id, book_name="独特书名XYZ", score=90)
        db_session.add(r)
        db_session.commit()

        resp = client.post("/srms/readingreport/search", json={
            "book_name": "独特书名", "page": 1, "page_size": 10,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_class_reports_search_with_filters(self, client, auth_headers, db_session):
        """班级报告搜索带筛选条件"""
        student = Student(student_no="CR_FILTER_S", name="报告筛选学生",
                          grade="五年级", class_name="3班")
        db_session.add(student)
        db_session.commit()
        db_session.refresh(student)

        r = ReadingRecord(student_id=student.id, book_name="筛选测试书", score=75, is_read=False)
        db_session.add(r)
        db_session.commit()

        resp = client.post("/srms/class-reports/search?grade=五年级&class_name=3班&is_read=false&page=1&page_size=10",
                           headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1


# ============ 用户管理补充测试 ============

class TestUserManagementEdgeCases:
    """用户管理边界测试"""

    def test_update_nonexistent_user(self, client, auth_headers):
        """更新不存在的用户"""
        resp = client.post("/user/save", json={
            "id": 99999, "name": "不存在",
        }, headers=auth_headers)
        assert resp.status_code == 404

    def test_delete_nonexistent_user(self, client, auth_headers):
        """删除不存在的用户"""
        resp = client.delete("/user/action?user_id=99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_register_duplicate_username(self, client, auth_headers, admin_user):
        """注册重复用户名"""
        resp = client.post("/user/register", json={
            "username": "admin", "password": "pass", "name": "重复", "role": 2,
        }, headers=auth_headers)
        assert resp.status_code == 400
        assert "已存在" in resp.json()["detail"]

    def test_search_users_with_keyword(self, client, auth_headers, admin_user):
        """按关键词搜索用户"""
        resp = client.post("/user/search", json={
            "keyword": "超级", "page": 1, "page_size": 10,
        }, headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_search_users_by_role(self, client, auth_headers, admin_user):
        """按角色筛选用户"""
        resp = client.post("/user/search", json={
            "role": 0, "page": 1, "page_size": 10,
        }, headers=auth_headers)
        assert resp.status_code == 200

    def test_update_user_password(self, client, auth_headers, db_session):
        """更新用户密码"""
        from app.core.security import hash_password as hp
        user = SysUser(username="pwd_update", password=hp("old"), name="密码更新", role=2, is_active=True)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        resp = client.post("/user/save", json={
            "id": user.id, "password": "new_password",
        }, headers=auth_headers)
        assert resp.status_code == 200

        # 验证新密码可以登录
        resp = client.post("/user/login", json={
            "username": "pwd_update", "password": "new_password",
        })
        assert resp.status_code == 200

    def test_teacher_class_crud(self, client, auth_headers, teacher_user, db_session):
        """教师班级 CRUD"""
        # 添加
        resp = client.post("/user/teacher_class", json={
            "teacher_id": teacher_user.id,
            "grade": "三年级", "class_num": "5", "class_name": "5班",
        }, headers=auth_headers)
        assert resp.status_code == 200
        tc_id = resp.json()["id"]

        # 查询
        resp = client.get(f"/user/teacher_class?teacher_id={teacher_user.id}",
                          headers=auth_headers)
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

        # 删除
        resp = client.delete(f"/user/teacher_class?class_id={tc_id}",
                             headers=auth_headers)
        assert resp.status_code == 200

    def test_delete_teacher_class_not_found(self, client, auth_headers):
        """删除不存在的教师班级"""
        resp = client.delete("/user/teacher_class?class_id=99999",
                             headers=auth_headers)
        assert resp.status_code == 404
