"""Schemas cho Tag — hình dạng dữ liệu vào/ra API liên quan tới tag."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TagResponse(BaseModel):
    """Một tag trả về client."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime
