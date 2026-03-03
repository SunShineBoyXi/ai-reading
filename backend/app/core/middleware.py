import logging
import threading
import time
from collections import defaultdict, deque

from fastapi import Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class SlidingWindowRateLimiter:
    """简单内存滑动窗口限流器（单进程）。"""

    def __init__(self, limit: int, window_seconds: int):
        self.limit = limit
        self.window_seconds = window_seconds
        self._events: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.time()
        window_start = now - self.window_seconds

        with self._lock:
            q = self._events[key]
            while q and q[0] <= window_start:
                q.popleft()

            if len(q) >= self.limit:
                return False

            q.append(now)
            return True


ai_chat_rate_limiter = SlidingWindowRateLimiter(limit=20, window_seconds=60)


async def internal_server_error_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server error at %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器开小差了，请稍后重试"},
    )
