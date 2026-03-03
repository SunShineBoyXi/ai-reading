from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ---- Auth ----
class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: str
    role: int


# ---- User ----
class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    class_name: str = ""
    role: int = 2

class UserUpdate(BaseModel):
    id: int
    username: Optional[str] = None
    password: Optional[str] = None
    name: Optional[str] = None
    class_name: Optional[str] = None
    role: Optional[int] = None

class UserOut(BaseModel):
    id: int
    username: str
    name: str
    class_name: str
    role: int
    is_active: bool
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class UserSearch(BaseModel):
    keyword: str = ""
    role: Optional[int] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ---- Teacher Class ----
class TeacherClassCreate(BaseModel):
    teacher_id: int
    grade: str
    class_num: str
    class_name: str
    is_primary: bool = False

class TeacherClassOut(BaseModel):
    id: int
    teacher_id: int
    grade: str
    class_num: str
    class_name: str
    is_primary: bool
    class Config:
        from_attributes = True


# ---- Student ----
class StudentCreate(BaseModel):
    student_no: str
    account: str = ""
    name: str = Field(..., max_length=50)
    grade: str = ""
    class_name: str = ""

class StudentUpdate(BaseModel):
    id: int
    student_no: Optional[str] = None
    account: Optional[str] = None
    name: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = None

class StudentOut(BaseModel):
    id: int
    student_no: str
    account: str
    name: str
    grade: str
    class_name: str
    reading_count: int = 0
    total_score: float = 0
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class StudentSearch(BaseModel):
    keyword: str = ""
    grades: List[str] = []
    classes: List[str] = []
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

class StudentLogin(BaseModel):
    name: str
    student_no: str


# ---- Reading Record ----
class ReadingRecordCreate(BaseModel):
    student_id: int
    book_name: str = Field(..., min_length=1)
    report: str = ""
    score: float = Field(default=0, ge=0, le=100)
    chat_id: str = ""

class ReadingRecordUpdate(BaseModel):
    id: int
    book_name: Optional[str] = None
    report: Optional[str] = None
    score: Optional[float] = None
    is_read: Optional[bool] = None
    reader: Optional[str] = None

class ReadingRecordOut(BaseModel):
    id: int
    student_id: int
    book_name: str
    report: str
    score: float
    chat_id: str
    is_read: bool
    reader: str
    reading_time: Optional[datetime] = None
    created_at: Optional[datetime] = None
    student_name: str = ""
    student_no: str = ""
    class Config:
        from_attributes = True

class ReadingRecordSearch(BaseModel):
    student_id: Optional[int] = None
    book_name: str = ""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


# ---- Chat ----
class ChatCreate(BaseModel):
    student_id: int
    chat_id: str
    app_id: str = ""
    title: str = ""

class ChatOut(BaseModel):
    id: int
    student_id: int
    chat_id: str
    app_id: str
    title: str
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True


# ---- AI Chat ----
class ChatMessageItem(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str

class AIChatRequest(BaseModel):
    message: str
    chat_id: str = ""
    app_id: str = ""
    student_id: Optional[int] = None
    history: List[ChatMessageItem] = Field(default_factory=list, description="历史消息列表")


# ---- Discussion ----
class DiscussionCreate(BaseModel):
    title: str
    description: str = ""
    grade: str = ""
    class_name: str = ""
    mode: int = 0
    is_public: bool = True
    access_code: str = ""
    story_tags: List[str] = []

class DiscussionOut(BaseModel):
    id: int
    title: str
    description: str
    creator_id: Optional[int] = None
    creator_name: str = ""
    grade: str
    class_name: str
    mode: int
    is_public: bool
    ai_summary: str
    story_tags: list
    is_pinned: bool
    message_count: int = 0
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class MessageCreate(BaseModel):
    content: str
    msg_type: str = "text"
    stance: str = ""

class MessageOut(BaseModel):
    id: int
    discussion_id: int
    sender_id: Optional[int] = None
    sender_name: str = ""
    content: str
    msg_type: str
    stance: str
    sent_at: Optional[datetime] = None
    class Config:
        from_attributes = True

class VerifyAccessCode(BaseModel):
    access_code: str


# ---- Common ----
class PageResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int

class StatsOut(BaseModel):
    total_students: int = 0
    total_classes: int = 0
    total_grades: int = 0
    total_records: int = 0
    read_count: int = 0
    unread_count: int = 0
