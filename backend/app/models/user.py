"""Model User — bảng 'users' trong database.

Mỗi class kế thừa Base = một bảng. Mỗi thuộc tính = một cột.
Dùng cú pháp SQLAlchemy 2.0: Mapped[...] + mapped_column(...).
"""

from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    # Khóa chính tự tăng. Mapped[int] báo cho cả Python lẫn DB biết kiểu.
    id: Mapped[int] = mapped_column(primary_key=True)

    # Email duy nhất + có index để tìm nhanh khi login.
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    # Lưu mật khẩu đã HASH (task #5 sẽ hash bằng bcrypt), không bao giờ lưu thô.
    hashed_password: Mapped[str] = mapped_column(String(255))

    # Cờ tài khoản còn hoạt động không.
    is_active: Mapped[bool] = mapped_column(default=True)

    # Thời điểm tạo, do DB tự điền (server_default) bằng hàm now() của Postgres.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"
