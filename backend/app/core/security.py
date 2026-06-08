"""Tiện ích bảo mật: hash mật khẩu và tạo/giải mã JWT.

Tách riêng ở đây để mọi nơi (service, dependency) dùng chung, không lặp code.
"""

from datetime import UTC, datetime, timedelta

import bcrypt
import jwt

from app.core.config import settings

# Hai loại token, phân biệt bằng trường "type" trong payload.
ACCESS_TOKEN = "access"
REFRESH_TOKEN = "refresh"


# ---------- Mật khẩu ----------
def hash_password(password: str) -> str:
    """Băm mật khẩu thô thành chuỗi hash một chiều (kèm salt ngẫu nhiên)."""
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return hashed.decode()


def verify_password(password: str, hashed: str) -> bool:
    """So sánh mật khẩu thô với hash đã lưu. Không bao giờ giải mã ngược."""
    return bcrypt.checkpw(password.encode(), hashed.encode())


# ---------- JWT ----------
def _create_token(subject: str, token_type: str, expires_delta: timedelta) -> str:
    """Tạo một JWT chứa: sub (id user), type, iat (lúc tạo), exp (hết hạn)."""
    now = datetime.now(UTC)
    payload = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str) -> str:
    return _create_token(
        subject,
        ACCESS_TOKEN,
        timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_refresh_token(subject: str) -> str:
    return _create_token(
        subject,
        REFRESH_TOKEN,
        timedelta(days=settings.refresh_token_expire_days),
    )


def decode_token(token: str) -> dict:
    """Giải mã & xác thực chữ ký + hạn dùng. Token sai/hết hạn -> ném PyJWTError."""
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
