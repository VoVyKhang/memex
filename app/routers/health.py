"""Router cho health check.

routers/ là tầng HTTP: ánh xạ "URL nào -> hàm nào", nhận request và trả response.
APIRouter cho phép tách route ra từng file rồi gắn vào app chính trong main.py.
"""

from fastapi import APIRouter

from app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Endpoint kiểm tra app còn sống không.

    response_model=HealthResponse báo cho FastAPI: dữ liệu trả về phải khớp
    schema này, nếu không sẽ báo lỗi. Đây là cách FastAPI đảm bảo API "đúng hợp đồng".
    """
    return HealthResponse(status="ok", app_name="memex", version="0.1.0")
