"""
性能测试 - 关键 API 响应时间基线
目标:
  - 登录接口 < 200ms
  - 学生列表接口 < 300ms
  - 阅读记录查询 < 300ms
  - 批量导入（100条）< 2s
  - 并发测试：10 个并发请求无错误
"""
import time
import pytest
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi.testclient import TestClient

from app.core.security import hash_password, create_access_token
from app.models.user import SysUser
from app.models.student import Student, ReadingRecord


class TestPerformanceBaseline:
    """性能基线测试"""

    @pytest.fixture(autouse=True)
    def setup_perf_data(self, client, db_session, admin_user, admin_token):
        """准备性能测试数据"""
        self.client = client
        self.db = db_session
        self.admin = admin_user
        self.token = admin_token
        self.headers = {"Authorization": f"Bearer {self.token}"}

        # 批量创建 50 个学生 + 每人 2 条阅读记录
        students = []
        for i in range(50):
            s = Student(
                student_no=f"PERF{i:04d}",
                account=f"perf{i}",
                name=f"性能学生{i}",
                grade="三年级",
                class_name="1班",
            )
            students.append(s)
        db_session.add_all(students)
        db_session.commit()

        records = []
        for s in students:
            db_session.refresh(s)
            for j in range(2):
                r = ReadingRecord(
                    student_id=s.id,
                    book_name=f"测试书籍{j}",
                    report=f"报告内容{j}",
                    score=80.0 + j,
                )
                records.append(r)
        db_session.add_all(records)
        db_session.commit()

    def _measure(self, func, *args, **kwargs):
        """测量函数执行时间（毫秒）"""
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return result, elapsed_ms

    # ---- 登录接口 < 200ms ----
    def test_login_performance(self):
        """登录接口响应时间 < 200ms"""
        resp, ms = self._measure(
            self.client.post,
            "/user/login",
            json={"username": "admin", "password": "admin123"},
        )
        assert resp.status_code == 200
        assert ms < 200, f"登录接口耗时 {ms:.1f}ms，超过 200ms 阈值"

    # ---- 学生列表接口 < 300ms ----
    def test_student_search_performance(self):
        """学生列表查询响应时间 < 300ms"""
        resp, ms = self._measure(
            self.client.post,
            "/srms/student/search",
            json={"keyword": "", "page": 1, "page_size": 20},
            headers=self.headers,
        )
        assert resp.status_code == 200
        assert ms < 300, f"学生列表接口耗时 {ms:.1f}ms，超过 300ms 阈值"

    # ---- 阅读记录查询 < 300ms ----
    def test_reading_search_performance(self):
        """阅读记录查询响应时间 < 300ms"""
        resp, ms = self._measure(
            self.client.post,
            "/srms/readingreport/search",
            json={"page": 1, "page_size": 20},
            headers=self.headers,
        )
        assert resp.status_code == 200
        assert ms < 300, f"阅读记录查询耗时 {ms:.1f}ms，超过 300ms 阈值"

    # ---- 批量导入 100 条 < 2s ----
    def test_bulk_create_students_performance(self):
        """批量创建 100 个学生 < 2s"""
        start = time.perf_counter()
        for i in range(100):
            resp = self.client.post(
                "/srms/student/save",
                json={
                    "student_no": f"BULK{i:04d}",
                    "name": f"批量学生{i}",
                    "grade": "四年级",
                    "class_name": "2班",
                },
                headers=self.headers,
            )
            assert resp.status_code == 200
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert elapsed_ms < 2000, f"批量创建 100 学生耗时 {elapsed_ms:.1f}ms，超过 2000ms 阈值"

    # ---- 快速连续请求：10 个请求无错误 ----
    def test_rapid_sequential_requests_no_errors(self):
        """10 个快速连续请求，验证无错误（SQLite 不支持真并发）"""
        errors = []
        for i in range(10):
            resp = self.client.post(
                "/srms/readingreport/search",
                json={"page": 1, "page_size": 10},
                headers=self.headers,
            )
            if resp.status_code != 200:
                errors.append(f"req {i}: status {resp.status_code}")

        assert len(errors) == 0, f"连续请求中有 {len(errors)} 个错误: {errors}"

    # ---- 用户搜索性能 ----
    def test_user_search_performance(self):
        """用户搜索响应时间 < 300ms"""
        resp, ms = self._measure(
            self.client.post,
            "/user/search",
            json={"keyword": "", "page": 1, "page_size": 20},
            headers=self.headers,
        )
        assert resp.status_code == 200
        assert ms < 300, f"用户搜索耗时 {ms:.1f}ms，超过 300ms 阈值"

    # ---- 健康检查性能 ----
    def test_health_check_performance(self):
        """健康检查 < 50ms"""
        resp, ms = self._measure(self.client.get, "/health")
        assert resp.status_code == 200
        assert ms < 50, f"健康检查耗时 {ms:.1f}ms，超过 50ms 阈值"

    # ---- 快速连续登录 ----
    def test_rapid_sequential_login_no_errors(self):
        """10 个快速连续登录请求"""
        errors = []
        for i in range(10):
            resp = self.client.post(
                "/user/login",
                json={"username": "admin", "password": "admin123"},
            )
            if resp.status_code != 200:
                errors.append(f"req {i}: status {resp.status_code}")

        assert len(errors) == 0, f"连续登录有 {len(errors)} 个错误: {errors}"
