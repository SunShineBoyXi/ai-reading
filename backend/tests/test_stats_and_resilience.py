from datetime import datetime, timedelta

from app.models.student import ReadingRecord, StudentChat


def test_reading_trend_30d_with_data(client, auth_headers, sample_student, db_session):
    now = datetime.now()
    db_session.add_all(
        [
            ReadingRecord(student_id=sample_student.id, book_name="A", score=80, reading_time=now - timedelta(days=1)),
            ReadingRecord(student_id=sample_student.id, book_name="B", score=88, reading_time=now - timedelta(days=1)),
            ReadingRecord(student_id=sample_student.id, book_name="C", score=90, reading_time=now - timedelta(days=3)),
            ReadingRecord(student_id=sample_student.id, book_name="D", score=92, reading_time=now - timedelta(days=40)),
        ]
    )
    db_session.commit()

    resp = client.get("/api/stats/reading-trend-30d", headers=auth_headers)
    assert resp.status_code == 200

    rows = resp.json()
    assert isinstance(rows, list)
    assert all("date" in row and "count" in row for row in rows)

    total_in_30d = sum(item["count"] for item in rows)
    assert total_in_30d == 3


def test_agent_usage_ratio_with_data(client, auth_headers, sample_student, db_session):
    db_session.add_all(
        [
            StudentChat(student_id=sample_student.id, chat_id="c1", app_id="reader"),
            StudentChat(student_id=sample_student.id, chat_id="c2", app_id="reader"),
            StudentChat(student_id=sample_student.id, chat_id="c3", app_id="writer"),
            StudentChat(student_id=sample_student.id, chat_id="c4", app_id=""),
        ]
    )
    db_session.commit()

    resp = client.get("/api/stats/agent-usage-ratio", headers=auth_headers)
    assert resp.status_code == 200

    rows = resp.json()
    assert isinstance(rows, list)
    assert len(rows) >= 3

    by_app = {row["app_id"]: row for row in rows}
    assert by_app["reader"]["count"] == 2
    assert by_app["writer"]["count"] == 1
    assert by_app["unknown"]["count"] == 1

    ratio_sum = sum(float(row["ratio"]) for row in rows)
    assert abs(ratio_sum - 1.0) < 1e-6


def test_ai_chat_rate_limit_path(client, student_headers, monkeypatch):
    from app.api.ai_chat import ai_chat_rate_limiter

    monkeypatch.setattr(ai_chat_rate_limiter, "allow", lambda key: False)

    resp = client.post(
        "/api/chat",
        json={"message": "hello"},
        headers=student_headers,
    )
    assert resp.status_code == 429
    assert "频繁" in resp.json()["detail"]


def test_internal_exception_handler_returns_500():
    from fastapi.testclient import TestClient
    from main import app

    path = "/__test_raise_500__"
    if not any(getattr(route, "path", None) == path for route in app.routes):
        @app.get(path)
        def _raise_500_for_test():
            raise RuntimeError("boom")

    with TestClient(app, raise_server_exceptions=False) as test_client:
        resp = test_client.get(path)

    assert resp.status_code == 500
    assert resp.json()["detail"] == "服务器开小差了，请稍后重试"
