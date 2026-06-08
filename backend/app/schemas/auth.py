"""Schemas cho luồng xác thực (token)."""

from pydantic import BaseModel


class Token(BaseModel):
    """Cặp token trả về sau khi login / refresh thành công."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Body khi client xin access token mới."""

    refresh_token: str
