"""Business logic cho upload file: validate + lưu vào đĩa, trả về URL.

Chưa lưu metadata vào DB (Sprint 3 mới gắn file vào pipeline OCR). Giai đoạn này
chỉ cần: nhận file -> kiểm tra hợp lệ -> lưu an toàn -> trả URL để đính vào note.
"""

import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings

# Các loại file cho phép: map content-type -> đuôi file chuẩn hóa.
ALLOWED_TYPES: dict[str, str] = {
    "application/pdf": ".pdf",
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "text/markdown": ".md",
    "text/plain": ".txt",  # nhiều client gửi .md dưới dạng text/plain
}


def _upload_path() -> Path:
    """Trả về thư mục lưu file, tự tạo nếu chưa có."""
    path = Path(settings.upload_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


async def save_upload(file: UploadFile) -> dict:
    """Validate loại + dung lượng rồi lưu file với tên ngẫu nhiên.

    - Chặn loại file lạ (415) để tránh lưu thứ không mong muốn.
    - Đặt tên bằng uuid -> tránh trùng tên và tránh path traversal từ tên gốc.
    - Giới hạn dung lượng (413) theo settings.max_upload_mb.
    Trả về dict mô tả file (tên gốc, url, size, content_type).
    """
    extension = ALLOWED_TYPES.get(file.content_type or "")
    if extension is None:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Loại file không được hỗ trợ: {file.content_type}",
        )

    content = await file.read()  # file <= 10MB nên đọc thẳng vào RAM là ổn
    max_bytes = settings.max_upload_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File vượt quá {settings.max_upload_mb}MB",
        )

    stored_name = f"{uuid.uuid4().hex}{extension}"
    (_upload_path() / stored_name).write_bytes(content)

    return {
        "filename": file.filename,          # tên gốc người dùng đặt
        "url": f"/uploads/{stored_name}",   # đường dẫn truy cập (xem StaticFiles)
        "size": len(content),
        "content_type": file.content_type,
    }
