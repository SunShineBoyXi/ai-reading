import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user

router = APIRouter(prefix="/api/files", tags=["文件管理"])

ALLOWED_TYPES = {".pdf", ".docx", ".txt", ".doc", ".xlsx", ".xls"}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")

    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过10MB限制")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    saved_name = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(settings.UPLOAD_DIR, saved_name)
    with open(path, "wb") as f:
        f.write(content)

    return {
        "filename": file.filename,
        "saved_name": saved_name,
        "size": len(content),
        "url": f"/api/files/download/{saved_name}",
    }


@router.get("/list")
def list_files(current_user=Depends(get_current_user)):
    if not os.path.exists(settings.UPLOAD_DIR):
        return []
    files = []
    for name in os.listdir(settings.UPLOAD_DIR):
        path = os.path.join(settings.UPLOAD_DIR, name)
        if os.path.isfile(path):
            files.append({
                "name": name,
                "size": os.path.getsize(path),
                "url": f"/api/files/download/{name}",
            })
    return files


@router.get("/download/{filename}")
def download_file(filename: str, current_user=Depends(get_current_user)):
    # 防止路径遍历攻击：校验解析后的真实路径仍在 UPLOAD_DIR 内
    upload_dir = os.path.realpath(settings.UPLOAD_DIR)
    path = os.path.realpath(os.path.join(upload_dir, filename))
    if not path.startswith(upload_dir + os.sep) and path != upload_dir:
        raise HTTPException(status_code=400, detail="非法文件路径")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="文件不存在")
    return FileResponse(path, filename=os.path.basename(path))
