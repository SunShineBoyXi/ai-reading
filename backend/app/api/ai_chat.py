import json
import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_student
from app.models.chat_message import ChatMessage
from app.core.middleware import ai_chat_rate_limiter
from app.models.student import Student
from app.schemas.schemas import AIChatRequest
import aiohttp
from typing import Optional

router = APIRouter(prefix="/api", tags=["AI对话"])

MAX_HISTORY_TURNS = 20  # 最多携带最近 20 轮历史


def _load_history(db: Session, chat_id: str) -> list[dict]:
    """从数据库加载历史消息"""
    rows = (
        db.query(ChatMessage)
        .filter(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.id.asc())
        .all()
    )
    return [{"role": r.role, "content": r.content} for r in rows]


def _save_message(db: Session, chat_id: str, role: str, content: str, student_id: Optional[int] = None):
    """保存单条消息到数据库"""
    msg = ChatMessage(chat_id=chat_id, role=role, content=content, student_id=student_id)
    db.add(msg)
    db.commit()


def _build_messages(history: list[dict], current_message: str) -> list[dict]:
    """构建发送给 AI 的消息列表，截取最近 N 轮"""
    messages = history[-MAX_HISTORY_TURNS * 2:]  # 每轮 user+assistant 两条
    messages.append({"role": "user", "content": current_message})
    return messages


async def stream_ai_response(messages: list[dict], chat_id: str, db: Session, student_id: Optional[int] = None):
    """SSE 流式调用 AI API，带多轮上下文"""
    if not settings.AI_API_KEY:
        yield f"data: {json.dumps({'error': 'AI API Key 未配置'}, ensure_ascii=False)}\n\n"
        return

    headers = {
        "Authorization": f"Bearer {settings.AI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.AI_MODEL,
        "messages": messages,
        "stream": True,
    }

    full_response = ""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{settings.AI_API_BASE}/chat/completions",
                headers=headers,
                json=payload,
            ) as resp:
                async for line in resp.content:
                    decoded = line.decode("utf-8").strip()
                    if not decoded:
                        continue
                    if decoded.startswith("data:"):
                        raw = decoded[5:].strip()
                        if raw == "[DONE]":
                            break
                        try:
                            chunk = json.loads(raw)
                            delta = chunk.get("choices", [{}])[0].get("delta", {})
                            if "content" in delta and delta["content"]:
                                full_response += delta["content"]
                        except (json.JSONDecodeError, IndexError, KeyError):
                            pass
                        yield decoded + "\n\n"
                    elif decoded:
                        yield f"data: {decoded}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"

    # 保存 AI 回复到数据库
    if full_response:
        _save_message(db, chat_id, "assistant", full_response, student_id)

    yield "data: [DONE]\n\n"


@router.post("/chat")
async def ai_chat(
    req: AIChatRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    student_id = current_student.id
    client_host = request.client.host if request.client else "unknown"
    rate_limit_key = f"student:{student_id}:ip:{client_host}"
    if not ai_chat_rate_limiter.allow(rate_limit_key):
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")
    chat_id = req.chat_id or str(uuid.uuid4())

    # 优先用前端传来的历史，否则从数据库加载
    if req.history:
        history = [{"role": m.role, "content": m.content} for m in req.history]
    else:
        history = _load_history(db, chat_id)

    # 保存用户消息
    _save_message(db, chat_id, "user", req.message, student_id)

    # 构建完整消息列表
    messages = _build_messages(history, req.message)

    return StreamingResponse(
        stream_ai_response(messages, chat_id, db, student_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Chat-Id": chat_id,
        },
    )


@router.get("/chat/history")
def get_chat_history(
    chat_id: str,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    """获取指定对话的历史消息（需学生认证）"""
    messages = _load_history(db, chat_id)
    return {"chat_id": chat_id, "messages": messages}


@router.post("/tts")
async def text_to_speech(
    text: str,
    voice: str = "zh-CN-XiaoxiaoNeural",
):
    """TTS 语音合成 - 预留接口"""
    return {"message": "TTS 接口待接入", "text": text, "voice": voice}
