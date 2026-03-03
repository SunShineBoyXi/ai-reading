from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import SysUser
from app.models.student import Student, ReadingRecord, StudentChat

router = APIRouter(prefix="/api", tags=["排行榜"])


@router.get("/student-ranking")
def student_ranking(
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """学生认证数量排行（阅读记录数）— 公开接口"""
    results = (
        db.query(
            Student.id,
            Student.name,
            Student.grade,
            Student.class_name,
            func.count(ReadingRecord.id).label("record_count"),
            func.coalesce(func.sum(ReadingRecord.score), 0).label("total_score"),
        )
        .outerjoin(ReadingRecord)
        .group_by(Student.id)
        .order_by(desc("record_count"))
        .limit(limit)
        .all()
    )
    return [
        {
            "rank": i + 1,
            "id": r.id,
            "name": r.name,
            "grade": r.grade,
            "class_name": r.class_name,
            "record_count": r.record_count,
            "total_score": float(r.total_score),
        }
        for i, r in enumerate(results)
    ]


@router.get("/usage-ranking")
def usage_ranking(
    limit: int = 20,
    db: Session = Depends(get_db),
):
    """使用量排行（聊天次数）— 公开接口"""
    results = (
        db.query(
            Student.id,
            Student.name,
            Student.grade,
            Student.class_name,
            func.count(StudentChat.id).label("chat_count"),
        )
        .outerjoin(StudentChat)
        .group_by(Student.id)
        .order_by(desc("chat_count"))
        .limit(limit)
        .all()
    )
    return [
        {
            "rank": i + 1,
            "id": r.id,
            "name": r.name,
            "grade": r.grade,
            "class_name": r.class_name,
            "chat_count": r.chat_count,
        }
        for i, r in enumerate(results)
    ]


@router.get("/stats/reading-by-grade")
def reading_by_grade(
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """各年级阅读数量统计"""
    results = (
        db.query(
            Student.grade,
            func.count(ReadingRecord.id).label("count"),
        )
        .join(ReadingRecord)
        .group_by(Student.grade)
        .all()
    )
    return [{"grade": r.grade, "count": r.count} for r in results]


@router.get("/stats/book-scores")
def book_scores(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """书籍评分统计"""
    results = (
        db.query(
            ReadingRecord.book_name,
            func.avg(ReadingRecord.score).label("avg_score"),
            func.count(ReadingRecord.id).label("count"),
        )
        .group_by(ReadingRecord.book_name)
        .order_by(desc("avg_score"))
        .limit(limit)
        .all()
    )
    return [
        {"book_name": r.book_name, "avg_score": round(float(r.avg_score), 1), "count": r.count}
        for r in results
    ]


@router.get("/stats/reading-trend-30d")
def reading_trend_30d(
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """近 30 天阅读趋势（按天聚合）。"""
    cutoff_dt = datetime.now() - timedelta(days=29)
    stat_date = func.date(func.coalesce(ReadingRecord.reading_time, ReadingRecord.created_at))

    results = (
        db.query(
            stat_date.label("stat_date"),
            func.count(ReadingRecord.id).label("count"),
        )
        .filter(func.coalesce(ReadingRecord.reading_time, ReadingRecord.created_at) >= cutoff_dt)
        .group_by(stat_date)
        .order_by(stat_date.asc())
        .all()
    )

    return [{"date": str(row.stat_date), "count": row.count} for row in results]


@router.get("/stats/agent-usage-ratio")
def agent_usage_ratio(
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """智能体使用占比（以会话数计数）。"""
    normalized_app = func.coalesce(func.nullif(StudentChat.app_id, ""), "unknown")
    results = (
        db.query(
            normalized_app.label("app_id"),
            func.count(StudentChat.id).label("count"),
        )
        .group_by(normalized_app)
        .order_by(desc("count"), normalized_app.asc())
        .all()
    )

    total = sum(row.count for row in results)
    if total == 0:
        return []

    return [
        {
            "app_id": row.app_id,
            "count": row.count,
            "ratio": round(row.count / total, 4),
            "value": row.count,
        }
        for row in results
    ]
