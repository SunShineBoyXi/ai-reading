"""
批量导入模块测试 - 覆盖 bulk_import.py 的各种场景
包括：parse_excel、bulk_import_users、bulk_import_students
"""
import io
import pytest
import openpyxl
from unittest.mock import patch, MagicMock
from app.models.user import SysUser
from app.models.student import Student
from app.core.security import hash_password


# ============ 辅助函数 ============

def make_excel_bytes(headers: list[str], rows: list[list]) -> bytes:
    """生成 Excel 文件的 bytes"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(headers)
    for row in rows:
        ws.append(row)
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()


def make_upload_file(content: bytes, filename: str = "test.xlsx"):
    """构造上传文件元组"""
    return {"file": (filename, io.BytesIO(content),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")}


# ============ parse_excel 单元测试 ============

class TestParseExcel:
    """测试 Excel 解析函数"""

    def test_parse_normal_excel(self):
        """正常 Excel 解析"""
        from app.api.bulk_import import parse_excel
        data = make_excel_bytes(
            ["账号", "姓名", "密码"],
            [["user1", "张三", "pass1"], ["user2", "李四", "pass2"]],
        )
        result = parse_excel(data)
        assert len(result) == 2
        assert result[0]["账号"] == "user1"
        assert result[0]["姓名"] == "张三"
        assert result[1]["账号"] == "user2"

    def test_parse_empty_excel(self):
        """空 Excel（只有表头，无数据行）"""
        from app.api.bulk_import import parse_excel
        data = make_excel_bytes(["账号", "姓名"], [])
        result = parse_excel(data)
        assert result == []

    def test_parse_header_only(self):
        """只有表头行"""
        from app.api.bulk_import import parse_excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["账号", "姓名"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        result = parse_excel(buf.read())
        assert result == []

    def test_parse_with_none_values(self):
        """包含 None 值的行"""
        from app.api.bulk_import import parse_excel
        data = make_excel_bytes(
            ["账号", "姓名", "密码"],
            [["user1", None, "pass1"]],
        )
        result = parse_excel(data)
        assert len(result) == 1
        assert result[0]["姓名"] == ""

    def test_parse_skip_empty_rows(self):
        """跳过全空行"""
        from app.api.bulk_import import parse_excel
        data = make_excel_bytes(
            ["账号", "姓名"],
            [["user1", "张三"], [None, None], ["user2", "李四"]],
        )
        result = parse_excel(data)
        assert len(result) == 2

    def test_parse_with_extra_columns(self):
        """数据列多于表头列时不报错"""
        from app.api.bulk_import import parse_excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["账号", "姓名"])
        ws.append(["user1", "张三", "extra_data"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        result = parse_excel(buf.read())
        assert len(result) == 1
        assert result[0]["账号"] == "user1"

    def test_parse_with_whitespace_headers(self):
        """表头含空格时自动 strip"""
        from app.api.bulk_import import parse_excel
        data = make_excel_bytes(
            [" 账号 ", " 姓名 "],
            [["user1", "张三"]],
        )
        result = parse_excel(data)
        assert "账号" in result[0]
        assert "姓名" in result[0]

    def test_parse_with_none_header(self):
        """表头含 None 时跳过该列"""
        from app.api.bulk_import import parse_excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["账号", None, "姓名"])
        ws.append(["user1", "ignored", "张三"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        result = parse_excel(buf.read())
        assert len(result) == 1
        assert "账号" in result[0]
        assert "姓名" in result[0]

    def test_parse_openpyxl_not_installed(self):
        """openpyxl 未安装时抛出 500"""
        from app.api.bulk_import import parse_excel
        from fastapi import HTTPException
        with patch.dict("sys.modules", {"openpyxl": None}):
            with pytest.raises((HTTPException, ImportError)):
                parse_excel(b"fake data")

    def test_parse_invalid_file_bytes(self):
        """非法文件内容"""
        from app.api.bulk_import import parse_excel
        with pytest.raises(Exception):
            parse_excel(b"this is not an excel file")

    def test_parse_single_row_file(self):
        """只有一行（表头）的文件"""
        from app.api.bulk_import import parse_excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.append(["账号"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        result = parse_excel(buf.read())
        assert result == []


# ============ 批量导入用户 API 测试 ============

class TestBulkImportUsers:
    """测试 /user/bulk_import 接口"""

    def test_import_users_success(self, client, auth_headers, db_session):
        """正常导入用户"""
        data = make_excel_bytes(
            ["账号", "姓名", "密码", "班级名称", "权限"],
            [
                ["newuser1", "新用户1", "pass123", "三年级1班", "2"],
                ["newuser2", "新用户2", "pass456", "三年级2班", "2"],
            ],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        result = resp.json()
        assert "成功 2 条" in result["message"]
        assert "跳过 0 条" in result["message"]
        # 验证数据库
        u1 = db_session.query(SysUser).filter(SysUser.username == "newuser1").first()
        assert u1 is not None
        assert u1.name == "新用户1"

    def test_import_users_empty_file(self, client, auth_headers):
        """空 Excel 文件"""
        data = make_excel_bytes(["账号", "姓名"], [])
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 400
        assert "空" in resp.json()["detail"]

    def test_import_users_duplicate(self, client, auth_headers, db_session):
        """重复用户名跳过"""
        existing = SysUser(
            username="dup_user", password=hash_password("123"),
            name="已存在", role=2, is_active=True,
        )
        db_session.add(existing)
        db_session.commit()

        data = make_excel_bytes(
            ["账号", "姓名", "密码"],
            [["dup_user", "重复用户", "pass"], ["brand_new", "新用户", "pass"]],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        result = resp.json()
        assert "成功 1 条" in result["message"]
        assert "跳过 1 条" in result["message"]

    def test_import_users_missing_required_fields(self, client, auth_headers):
        """缺少必填字段（账号或姓名为空）跳过"""
        data = make_excel_bytes(
            ["账号", "姓名", "密码"],
            [["", "无账号用户", "pass"], ["noname", "", "pass"], ["ok", "正常", "pass"]],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        result = resp.json()
        assert "成功 1 条" in result["message"]
        assert "跳过 2 条" in result["message"]

    def test_import_users_default_password(self, client, auth_headers, db_session):
        """密码为空时使用默认密码 123456"""
        data = make_excel_bytes(
            ["账号", "姓名", "密码"],
            [["default_pwd_user", "默认密码", ""]],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        user = db_session.query(SysUser).filter(SysUser.username == "default_pwd_user").first()
        assert user is not None
        from app.core.security import verify_password
        assert verify_password("123456", user.password)

    def test_import_users_default_role(self, client, auth_headers, db_session):
        """权限字段为空或非数字时默认为 2（教师）"""
        data = make_excel_bytes(
            ["账号", "姓名", "密码", "权限"],
            [
                ["role_empty", "空权限", "pass", ""],
                ["role_text", "文字权限", "pass", "abc"],
                ["role_zero", "超管权限", "pass", "0"],
            ],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        u1 = db_session.query(SysUser).filter(SysUser.username == "role_empty").first()
        assert u1.role == 2
        u2 = db_session.query(SysUser).filter(SysUser.username == "role_text").first()
        assert u2.role == 2
        u3 = db_session.query(SysUser).filter(SysUser.username == "role_zero").first()
        assert u3.role == 0

    def test_import_users_without_auth(self, client):
        """未登录不能导入"""
        data = make_excel_bytes(["账号", "姓名"], [["u", "n"]])
        resp = client.post("/user/bulk_import", files=make_upload_file(data))
        assert resp.status_code in (401, 403)

    def test_import_users_teacher_forbidden(self, client, teacher_headers):
        """教师角色无权导入用户"""
        data = make_excel_bytes(["账号", "姓名"], [["u", "n"]])
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=teacher_headers)
        assert resp.status_code == 403

    def test_import_users_large_batch(self, client, auth_headers, db_session):
        """大批量导入（50条）"""
        rows = [[f"batch_user_{i}", f"批量用户{i}", "pass"] for i in range(50)]
        data = make_excel_bytes(["账号", "姓名", "密码"], rows)
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        assert "成功 50 条" in resp.json()["message"]
        count = db_session.query(SysUser).filter(
            SysUser.username.like("batch_user_%")).count()
        assert count == 50

    def test_import_users_with_class_name(self, client, auth_headers, db_session):
        """导入带班级名称的用户"""
        data = make_excel_bytes(
            ["账号", "姓名", "密码", "班级名称"],
            [["cls_user", "班级用户", "pass", "三年级5班"]],
        )
        resp = client.post("/user/bulk_import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        user = db_session.query(SysUser).filter(SysUser.username == "cls_user").first()
        assert user.class_name == "三年级5班"


# ============ 批量导入学生 API 测试 ============

class TestBulkImportStudents:
    """测试 /srms/student/import 接口"""

    def test_import_students_success(self, client, auth_headers, db_session):
        """正常导入学生"""
        data = make_excel_bytes(
            ["学号", "账号", "姓名", "班级", "年级"],
            [
                ["STU001", "acc001", "学生1", "1班", "三年级"],
                ["STU002", "acc002", "学生2", "2班", "四年级"],
            ],
        )
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        result = resp.json()
        assert "成功 2 条" in result["message"]
        s1 = db_session.query(Student).filter(Student.student_no == "STU001").first()
        assert s1 is not None
        assert s1.name == "学生1"
        assert s1.grade == "三年级"

    def test_import_students_empty_file(self, client, auth_headers):
        """空 Excel"""
        data = make_excel_bytes(["学号", "姓名"], [])
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 400

    def test_import_students_duplicate_student_no(self, client, auth_headers, db_session):
        """重复学号跳过"""
        existing = Student(student_no="DUP001", name="已存在学生", account="acc")
        db_session.add(existing)
        db_session.commit()

        data = make_excel_bytes(
            ["学号", "账号", "姓名"],
            [["DUP001", "acc_dup", "重复学生"], ["NEW001", "acc_new", "新学生"]],
        )
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        assert "成功 1 条" in resp.json()["message"]
        assert "跳过 1 条" in resp.json()["message"]

    def test_import_students_missing_required(self, client, auth_headers):
        """缺少学号或姓名跳过"""
        data = make_excel_bytes(
            ["学号", "姓名", "班级"],
            [["", "无学号", "1班"], ["S999", "", "2班"], ["S888", "正常", "3班"]],
        )
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        assert "成功 1 条" in resp.json()["message"]
        assert "跳过 2 条" in resp.json()["message"]

    def test_import_students_without_auth(self, client):
        """未登录不能导入"""
        data = make_excel_bytes(["学号", "姓名"], [["S1", "N"]])
        resp = client.post("/srms/student/import", files=make_upload_file(data))
        assert resp.status_code in (401, 403)

    def test_import_students_large_batch(self, client, auth_headers, db_session):
        """大批量导入学生（50条）"""
        rows = [[f"BATCH_S{i:03d}", f"acc{i}", f"批量学生{i}", "1班", "三年级"]
                for i in range(50)]
        data = make_excel_bytes(["学号", "账号", "姓名", "班级", "年级"], rows)
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        assert "成功 50 条" in resp.json()["message"]

    def test_import_students_partial_fields(self, client, auth_headers, db_session):
        """只有必填字段（学号、姓名），其他为空"""
        data = make_excel_bytes(
            ["学号", "姓名"],
            [["PARTIAL001", "部分字段学生"]],
        )
        resp = client.post("/srms/student/import",
                           files=make_upload_file(data),
                           headers=auth_headers)
        assert resp.status_code == 200
        assert "成功 1 条" in resp.json()["message"]
        s = db_session.query(Student).filter(Student.student_no == "PARTIAL001").first()
        assert s is not None
        assert s.name == "部分字段学生"
