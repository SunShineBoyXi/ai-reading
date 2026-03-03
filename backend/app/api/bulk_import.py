from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role, hash_password
from app.models.user import SysUser
from app.models.student import Student
import io

router = APIRouter(tags=["批量导入"])


def parse_excel(file_bytes: bytes) -> list[dict]:
    """解析 Excel 文件，返回行数据列表"""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(file_bytes))
        ws = wb.active
        rows = list(ws.iter_rows(values_only=True))
        if len(rows) < 2:
            return []
        headers = [str(h).strip() if h else "" for h in rows[0]]
        data = []
        for row in rows[1:]:
            item = {}
            for i, val in enumerate(row):
                if i < len(headers) and headers[i]:
                    item[headers[i]] = str(val).strip() if val is not None else ""
            if any(item.values()):
                data.append(item)
        return data
    except ImportError:
        raise HTTPException(status_code=500, detail="服务器未安装 openpyxl，无法解析 Excel")


@router.post("/user/bulk_import")
async def bulk_import_users(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(require_role(0, 1)),
):
    """批量导入用户 Excel列: 账号、姓名、密码、班级名称、权限"""
    content = await file.read()
    rows = parse_excel(content)
    if not rows:
        raise HTTPException(status_code=400, detail="Excel 为空或格式不正确")

    created, skipped = 0, 0
    field_map = {"账号": "username", "姓名": "name", "密码": "password", "班级名称": "class_name", "权限": "role"}

    for row in rows:
        mapped = {}
        for cn, en in field_map.items():
            mapped[en] = row.get(cn, "")

        if not mapped.get("username") or not mapped.get("name"):
            skipped += 1
            continue
        if db.query(SysUser).filter(SysUser.username == mapped["username"]).first():
            skipped += 1
            continue

        role = int(mapped.get("role", 2)) if mapped.get("role", "").isdigit() else 2
        user = SysUser(
            username=mapped["username"],
            password=hash_password(mapped.get("password") or "123456"),
            name=mapped["name"],
            class_name=mapped.get("class_name", ""),
            role=role,
        )
        db.add(user)
        created += 1

    db.commit()
    return {"message": f"导入完成：成功 {created} 条，跳过 {skipped} 条"}


@router.post("/srms/student/import")
async def bulk_import_students(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: SysUser = Depends(get_current_user),
):
    """批量导入学生 Excel列: 学号、账号、姓名、班级、年级"""
    content = await file.read()
    rows = parse_excel(content)
    if not rows:
        raise HTTPException(status_code=400, detail="Excel 为空或格式不正确")

    created, skipped = 0, 0
    field_map = {"学号": "student_no", "账号": "account", "姓名": "name", "班级": "class_name", "年级": "grade"}

    for row in rows:
        mapped = {}
        for cn, en in field_map.items():
            mapped[en] = row.get(cn, "")

        if not mapped.get("student_no") or not mapped.get("name"):
            skipped += 1
            continue
        if db.query(Student).filter(Student.student_no == mapped["student_no"]).first():
            skipped += 1
            continue

        student = Student(**mapped)
        db.add(student)
        created += 1

    db.commit()
    return {"message": f"导入完成：成功 {created} 条，跳过 {skipped} 条"}
