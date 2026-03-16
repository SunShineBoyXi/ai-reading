"""批量操作相关的 Schema 定义"""
from pydantic import BaseModel, Field
from typing import List, Optional


# ---- 学生批量操作 ----
class BatchDeleteRequest(BaseModel):
    """批量删除请求"""
    ids: List[int] = Field(..., min_length=1, description="学生ID列表")


class BatchAssignClassRequest(BaseModel):
    """批量分配班级请求"""
    ids: List[int] = Field(..., min_length=1, description="学生ID列表")
    grade: str = Field(..., min_length=1, description="年级")
    class_name: str = Field(..., min_length=1, description="班级名称")


class BatchToggleStatusRequest(BaseModel):
    """批量启用/禁用请求（预留字段，当前 Student 表无 is_active）"""
    ids: List[int] = Field(..., min_length=1, description="学生ID列表")
    is_active: bool = Field(..., description="启用状态")


class BatchResetPasswordRequest(BaseModel):
    """批量重置密码请求（预留字段，当前 Student 表无密码）"""
    ids: List[int] = Field(..., min_length=1, description="学生ID列表")
    new_password: str = Field(default="123456", description="新密码，默认123456")


class BatchOperationResult(BaseModel):
    """批量操作结果"""
    success_count: int = Field(..., description="成功数量")
    fail_count: int = Field(..., description="失败数量")
    total: int = Field(..., description="总数量")
    failed_items: List[dict] = Field(default_factory=list, description="失败项详情")
    message: str = Field(default="", description="操作消息")


# ---- 阅读任务批量操作 ----
class BatchAssignTaskRequest(BaseModel):
    """批量分配阅读任务"""
    task_ids: List[int] = Field(..., min_length=1, description="任务ID列表")
    student_ids: List[int] = Field(..., min_length=1, description="学生ID列表")


class BatchDeleteTaskRequest(BaseModel):
    """批量删除阅读任务"""
    task_ids: List[int] = Field(..., min_length=1, description="任务ID列表")


class BatchUpdateDeadlineRequest(BaseModel):
    """批量更新截止时间"""
    task_ids: List[int] = Field(..., min_length=1, description="任务ID列表")
    deadline: str = Field(..., description="新的截止时间，ISO格式")
