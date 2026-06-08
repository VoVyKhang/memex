"""Router cho health check.

routers/ là tầng HTTP: ánh xạ "URL nào -> hàm nào", nhận request và trả response.
APIRouter cho phép tách route ra từng file rồi gắn vào app chính trong main.py.
"""

from fastapi import APIRouter

from app.core.config import settings
from app.schemas.health import HealthResponse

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
