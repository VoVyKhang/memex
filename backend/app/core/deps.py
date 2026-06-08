"""Dependencies dùng chung cho các route — đặc biệt là xác thực.

get_current_user là "người gác cổng": route nào cần đăng nhập chỉ việc
khai báo `Depends(get_current_user)` là tự động được bảo vệ.
"""

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import ACCESS_TOKEN, decode_token
from app.models.user import User
from app.services.user_service import get_user_by_id

# Báo cho FastAPI: token lấy từ header "Authorization: Bearer <token>".
# tokenUrl trỏ tới endpoint login -> giúp nút "Authorize" ở /docs hoạt động.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Giải mã access token -> lấy user tương ứng. Token sai/hết hạn -> 401."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token không hợp lệ hoặc đã hết hạn",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(token)
        # Chỉ chấp nhận ACCESS token ở đây (không cho dùng refresh để gọi API).
        if payload.get("type") != ACCESS_TOKEN:
            raise credentials_error
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_error
    except jwt.PyJWTError:
        raise credentials_error

    user = await get_user_by_id(db, int(user_id))
    if user is None:
        raise credentials_error
    return user
