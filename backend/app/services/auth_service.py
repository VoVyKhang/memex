"""Business logic xác thực."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_password
from app.models.user import User
from app.services.user_service import get_user_by_email


async def authenticate_user(
    db: AsyncSession, email: str, password: str
) -> User | None:
    """Kiểm tra email + mật khẩu. Trả user nếu đúng, None nếu sai.

    Cố tình KHÔNG nói rõ sai email hay sai mật khẩu -> tránh lộ user nào tồn tại.
    """
    user = await get_user_by_email(db, email)
    if user is None:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
