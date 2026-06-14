"""Model Tag — bảng 'tags' trong database.

Tag được gắn theo từng user (mỗi user có "không gian tag" riêng): hai user khác
nhau có thể cùng có tag tên "python" mà không đụng nhau.
Quan hệ Note ↔ Tag là many-to-many, khai báo ở app/models/note.py.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Tag(Base):
    __tablename__ = "tags"

    # Một user không được có 2 tag trùng tên -> ràng buộc UNIQUE(user_id, name).
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_tags_user_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def __repr__(self) -> str:
        return f"<Tag id={self.id} name={self.name!r} user_id={self.user_id}>"
