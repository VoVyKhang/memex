"""Điểm khởi động của ứng dụng.

main.py tạo instance FastAPI và gắn (include) các router vào.
Uvicorn sẽ trỏ tới biến `app` ở đây: `uvicorn app.main:app`.
"""

from fastapi import FastAPI

from app.routers import health

app = FastAPI(
    title="memex — AI Second Brain",
    description="Backend cho AI Second Brain: lưu trữ note và chat RAG.",
    version="0.1.0",
)

# Gắn router health vào app. Sau này mỗi feature (notes, auth, chat...) sẽ là
# một router riêng và được include tương tự tại đây.
app.include_router(health.router)


@app.get("/")
async def root() -> dict[str, str]:
    """Endpoint gốc, chào mừng + chỉ đường tới docs."""
    return {"message": "memex API. Xem tài liệu tại /docs"}
