"""操作日志工具函数"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import Request
from app.models.operation_log import OperationLog
from app.models.user import SysUser


def log_operation(
    db: Session,
    user: SysUser,
    operation: str,
    resource_type: str = "",
    resource_ids: Optional[List[int]] = None,
    details: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None,
    status: str = "success",
    error_message: str = "",
):
    """记录操作日志
    
    Args:
        db: 数据库会话
        user: 当前用户
        operation: 操作类型，如 "batch_delete_students"
        resource_type: 资源类型，如 "student", "task"
        resource_ids: 操作的资源ID列表
        details: 操作详情（JSON）
        request: FastAPI Request 对象（用于获取 IP 和 User-Agent）
        status: 操作状态 "success" 或 "failed"
        error_message: 错误信息
    """
    try:
        ip_address = ""
        user_agent = ""
        
        if request:
            # 获取真实 IP（考虑代理）
            ip_address = request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
            if not ip_address:
                ip_address = request.headers.get("X-Real-IP", "")
            if not ip_address and request.client:
                ip_address = request.client.host
            
            user_agent = request.headers.get("User-Agent", "")[:500]
        
        log = OperationLog(
            user_id=user.id,
            username=user.username,
            operation=operation,
            resource_type=resource_type,
            resource_ids=resource_ids or [],
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
            status=status,
            error_message=error_message,
        )
        
        db.add(log)
        db.commit()
        
    except Exception as e:
        # 日志记录失败不应影响主业务
        print(f"操作日志记录失败: {str(e)}")
        db.rollback()
