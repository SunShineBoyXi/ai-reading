from fastapi import APIRouter


def test_student_search_uses_aggregated_stats(client, auth_headers, sample_student, sample_record):
    resp = client.post(
        "/srms/student/search",
        json={"keyword": sample_student.name, "page": 1, "page_size": 10},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert data["items"][0]["reading_count"] >= 1
    assert data["items"][0]["total_score"] >= 0


def test_ai_chat_rate_limit(client, student_headers):
    from app.api import ai_chat as ai_chat_module

    original_limit = ai_chat_module.ai_chat_rate_limiter.limit
    original_window = ai_chat_module.ai_chat_rate_limiter.window_seconds
    ai_chat_module.ai_chat_rate_limiter.limit = 1
    ai_chat_module.ai_chat_rate_limiter.window_seconds = 60

    try:
        first = client.post("/api/chat", json={"message": "第一次"}, headers=student_headers)
        second = client.post("/api/chat", json={"message": "第二次"}, headers=student_headers)

        assert first.status_code == 200
        assert second.status_code == 429
    finally:
        ai_chat_module.ai_chat_rate_limiter.limit = original_limit
        ai_chat_module.ai_chat_rate_limiter.window_seconds = original_window


def test_global_exception_handler_returns_friendly_message():
    from fastapi.testclient import TestClient
    from main import app

    temp_router = APIRouter()

    @temp_router.get("/__phase1_raise")
    def _raise_error():
        raise RuntimeError("boom")

    app.include_router(temp_router)

    with TestClient(app, raise_server_exceptions=False) as test_client:
        resp = test_client.get("/__phase1_raise")

    assert resp.status_code == 500
    assert resp.json()["detail"] == "服务器开小差了，请稍后重试"
