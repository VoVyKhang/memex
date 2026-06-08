"""Business logic liên quan tới User (truy vấn & tạo user).

Tầng service: router gọi xuống đây, đây thao tác với DB qua model.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.user import User
from app.schemas.user import UserCreate


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    """Tìm user theo email. Trả None nếu không có."""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Lấy user theo khóa chính."""
    return await db.get(User, user_id)


async def create_user(db: AsyncSession, data: UserCreate) -> User:
    """Tạo user mới: hash mật khẩu rồi lưu vào DB."""
    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)  # nạp lại để có id & created_at do DB sinh
    return user
