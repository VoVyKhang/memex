"""Schemas cho Note — hình dạng dữ liệu vào/ra API liên quan tới note."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class NoteCreate(BaseModel):
    """Dữ liệu client gửi lên khi tạo note mới."""

    title: str = Field(min_length=1, max_length=255)
    content: str = ""
    # Danh sách tên tag; tag chưa tồn tại sẽ được tự tạo ở tầng service.
    tags: list[str] = []


class NoteUpdate(BaseModel):
    """Dữ liệu khi cập nhật note (partial update).

    Field nào không gửi thì giữ nguyên. Riêng `tags`: nếu gửi (kể cả []) thì
    THAY THẾ toàn bộ tag hiện tại bằng danh sách mới; không gửi thì giữ nguyên.
    """

    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = None
    tags: list[str] | None = None


class NoteResponse(BaseModel):
    """Một note trả về client."""

    # from_attributes=True: cho phép tạo schema này thẳng từ ORM object (model Note).
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str
    tags: list[str] = []
    created_at: datetime
    updated_at: datetime

    @field_validator("tags", mode="before")
    @classmethod
    def _tag_names(cls, value: list) -> list[str]:
        """ORM trả về list[Tag] (object); ở đây rút gọn còn list tên (str)."""
        return [t.name if hasattr(t, "name") else t for t in value]


class NoteListResponse(BaseModel):
    """Một trang danh sách note (pagination kiểu cursor).

    next_cursor = id để xin trang kế tiếp; None nghĩa là đã hết.
    Client gọi tiếp: GET /notes?cursor=<next_cursor>
    """

    items: list[NoteResponse]
    next_cursor: int | None = None


class NoteSearchResult(BaseModel):
    """Một kết quả tìm kiếm full-text.

    `headline` là đoạn trích đã được PostgreSQL bôi đậm (<b>...</b>) quanh từ khóa.
    `rank` là điểm liên quan (càng cao càng khớp).
    """

    id: int
    title: str
    headline: str
    rank: float
