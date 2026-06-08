"""Schemas cho User — hình dạng dữ liệu vào/ra API liên quan tới user."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    """Dữ liệu client gửi lên khi đăng ký."""

    email: EmailStr  # Pydantic tự validate đúng định dạng email
    password: str = Field(min_length=8, description="Tối thiểu 8 ký tự")


class UserResponse(BaseModel):
    """Dữ liệu trả về client. CHÚ Ý: không có hashed_password -> không lộ ra ngoài."""

    # from_attributes=True cho phép tạo schema này TỪ một ORM object (model User),
    # đọc thẳng các thuộc tính .id, .email... thay vì từ dict.
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime
