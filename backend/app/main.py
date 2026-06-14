"""Điểm khởi động của ứng dụng.

main.py tạo instance FastAPI và gắn (include) các router vào.
Uvicorn sẽ trỏ tới biến `app` ở đây: `uvicorn app.main:app`.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import auth, health, notes, tags, upload

app = FastAPI(
    title=f"{settings.app_name} — AI Second Brain",
    description="Backend cho AI Second Brain: lưu trữ note và chat RAG.",
    version=settings.version,
    debug=settings.debug,
)

# Gắn router health vào app. Sau này mỗi feature (notes, auth, chat...) sẽ là
# một router riêng và được include tương tự tại đây.
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(notes.router)
app.include_router(tags.router)
app.include_router(upload.router)

# Phục vụ file đã upload qua URL /uploads/<tên-file> (tạo thư mục nếu chưa có).
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


@app.get("/")
async def root() -> dict[str, str]:
    """Endpoint gốc, chào mừng + chỉ đường tới docs."""
    return {"message": "memex API. Xem tài liệu tại /docs"}
