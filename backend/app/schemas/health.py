"""Pydantic schemas cho health check.

schemas/ định nghĩa HÌNH DẠNG dữ liệu đi vào/ra API.
FastAPI dùng các class này để (1) validate dữ liệu và (2) tự sinh docs ở /docs.
"""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Dữ liệu trả về cho client khi gọi GET /health."""

    status: str
    app_name: str
    version: str


class DBHealthResponse(BaseModel):
    """Kết quả kiểm tra kết nối database."""

    database: str
