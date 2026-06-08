"""Router cho health check.

routers/ là tầng HTTP: ánh xạ "URL nào -> hàm nào", nhận request và trả response.
APIRouter cho phép tách route ra từng file rồi gắn vào app chính trong main.py.
"""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.schemas.health import DBHealthResponse, HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Endpoint kiểm tra app còn sống không.

    response_model=HealthResponse báo cho FastAPI: dữ liệu trả về phải khớp
    schema này, nếu không sẽ báo lỗi. Đây là cách FastAPI đảm bảo API "đúng hợp đồng".

    Giá trị app_name/version lấy từ settings (config tập trung), không hardcode.
    """
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.version,
    )


@router.get("/health/db", response_model=DBHealthResponse)
async def db_health_check(
    db: AsyncSession = Depends(get_db),
) -> DBHealthResponse:
    """Kiểm tra app kết nối được tới database không.

    `db: AsyncSession = Depends(get_db)` chính là DEPENDENCY INJECTION:
    FastAPI tự gọi get_db(), lấy session, "tiêm" vào tham số db, rồi tự đóng
    session sau khi xong. Ta chỉ việc dùng db để chạy một query đơn giản.
    """
    await db.execute(text("SELECT 1"))
    return DBHealthResponse(database="ok")
