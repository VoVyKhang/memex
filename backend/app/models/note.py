"""Model Note — bảng 'notes' trong database.

Mỗi note thuộc về đúng một user (many-to-one: nhiều note -> một user).
Mỗi note có thể có nhiều tag, và mỗi tag gắn cho nhiều note (many-to-many).
Dùng cú pháp SQLAlchemy 2.0: Mapped[...] + mapped_column(...).
"""

from datetime import datetime

from sqlalchemy import (
    Column,
    Computed,
    DateTime,
    ForeignKey,
    Index,
    String,
    Table,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.tag import Tag

# Bảng liên kết (association table) cho quan hệ many-to-many Note <-> Tag.
# Nó KHÔNG phải một model class — chỉ là bảng nối gồm 2 khóa ngoại làm khóa chính
# kép. Mỗi dòng nghĩa là "note X có tag Y".
note_tags = Table(
    "note_tags",
    Base.metadata,
    Column("note_id", ForeignKey("notes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Note(Base):
    __tablename__ = "notes"

    # Khai báo GIN index cho search_vector ở đây (khớp migration) để autogenerate
    # sau này không tưởng là index thừa rồi xóa.
    __table_args__ = (
        Index("ix_notes_search_vector", "search_vector", postgresql_using="gin"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    # Khóa ngoại trỏ tới users.id. ondelete="CASCADE": xóa user thì note cũng xóa theo.
    # index=True để lọc note theo user (WHERE user_id = ...) cho nhanh.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    title: Mapped[str] = mapped_column(String(255))

    # content là markdown, có thể rất dài -> dùng Text (không giới hạn 255 như String).
    content: Mapped[str] = mapped_column(Text, default="")

    # Quan hệ many-to-many tới Tag, đi qua bảng nối note_tags.
    # lazy="selectin": mỗi khi SELECT note, SQLAlchemy tự chạy thêm 1 query nạp tags
    # -> quan trọng với async (không nạp lazy theo kiểu truy cập thuộc tính được).
    tags: Mapped[list[Tag]] = relationship(
        secondary=note_tags, lazy="selectin"
    )

    # Cột tsvector phục vụ full-text search. Computed = DB TỰ tính từ title+content
    # (xem migration bd52f87553a6), app không bao giờ ghi tay. deferred=True để
    # không nạp cột nặng này trừ khi cần. Khai báo ở đây để Alembic biết cột tồn
    # tại -> autogenerate sau này không hiểu lầm là "thừa" rồi xóa mất.
    search_vector: Mapped[str | None] = mapped_column(
        TSVECTOR,
        Computed(
            "to_tsvector('english', coalesce(title, '') || ' ' || coalesce(content, ''))",
            persisted=True,
        ),
        nullable=True,
        deferred=True,
    )

    # DB tự điền lúc tạo.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # DB tự cập nhật mỗi lần UPDATE (onupdate). server_default cho hàng đã có sẵn.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        return f"<Note id={self.id} title={self.title!r} user_id={self.user_id}>"
