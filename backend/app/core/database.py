"""Kết nối database (SQLAlchemy async).

Định nghĩa 3 thứ dùng chung toàn app:
- engine: "đường ống" tới Postgres (quản lý connection pool).
- AsyncSessionLocal: "nhà máy" tạo ra các session làm việc.
- Base: lớp gốc cho mọi model (bảng) kế thừa.
- get_db: dependency cấp một session cho mỗi request rồi tự đóng.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    """Lớp gốc cho mọi ORM model.

    Mọi model (User, Note...) kế thừa Base. SQLAlchemy gom thông tin tất cả
    bảng vào Base.metadata — Alembic dùng cái này để so sánh & sinh migration.
    """


# Engine: tạo một lần, dùng suốt vòng đời app. echo=True sẽ in SQL ra console
# khi DEBUG bật — rất tiện để học xem SQLAlchemy sinh ra SQL gì.
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,  # tự kiểm tra connection còn sống trước khi dùng
)

# Nhà máy tạo session. expire_on_commit=False để object vẫn dùng được sau commit.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession]:
    """Dependency: cấp một AsyncSession cho mỗi request.

    Dùng trong router: `db: AsyncSession = Depends(get_db)`.
    `async with` đảm bảo session luôn được đóng dù request thành công hay lỗi.
    """
    async with AsyncSessionLocal() as session:
        yield session
