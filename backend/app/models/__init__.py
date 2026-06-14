"""Gom tất cả model vào một chỗ.

Import model ở đây để khi `import app.models` là mọi bảng được "đăng ký" vào
Base.metadata. Alembic dựa vào điều này để autogenerate migration đầy đủ.
"""

from app.models.note import Note, note_tags
from app.models.tag import Tag
from app.models.user import User

__all__ = ["Note", "Tag", "User", "note_tags"]
