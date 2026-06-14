"""Router cho Tags: liệt kê và xóa tag của user.

Tag chủ yếu được TẠO gián tiếp khi gắn vào note (xem notes router). Ở đây cung
cấp endpoint để xem toàn bộ tag và xóa tag không dùng nữa.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.tag import TagResponse
from app.services import tag_service

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("", response_model=list[TagResponse])
async def list_tags(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list:
    """Liệt kê toàn bộ tag của user đang đăng nhập."""
    return await tag_service.list_tags(db, user.id)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    """Xóa một tag (gỡ khỏi mọi note nhờ CASCADE). Note không bị xóa."""
    tag = await tag_service.get_tag(db, user.id, tag_id)
    if tag is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy tag"
        )
    await tag_service.delete_tag(db, tag)
