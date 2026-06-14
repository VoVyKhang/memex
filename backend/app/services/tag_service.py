"""Business logic cho Tag.

Điểm cốt lõi: get_or_create — khi gắn tag cho note, tag nào đã có thì dùng lại,
tag nào chưa có thì tạo mới. Mọi thao tác đều phạm vi theo user_id.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tag import Tag


def _normalize(names: list[str]) -> list[str]:
    """Chuẩn hóa tên tag: bỏ khoảng trắng thừa, viết thường, loại trùng & rỗng."""
    seen: dict[str, None] = {}
    for raw in names:
        name = raw.strip().lower()
        if name:
            seen.setdefault(name, None)  # dict giữ thứ tự + tự khử trùng
    return list(seen)


async def get_or_create_tags(
    db: AsyncSession, user_id: int, names: list[str]
) -> list[Tag]:
    """Trả về list Tag tương ứng `names`, tự tạo tag nào của user chưa có.

    Lưu ý: hàm này CHỈ add tag mới vào session (flush để có id), KHÔNG commit —
    để việc commit do hàm gọi (create_note/update_note) quyết định, đảm bảo
    note + tag được lưu trong cùng một transaction (toàn vẹn dữ liệu).
    """
    wanted = _normalize(names)
    if not wanted:
        return []

    # Lấy các tag đã tồn tại của user.
    result = await db.execute(
        select(Tag).where(Tag.user_id == user_id, Tag.name.in_(wanted))
    )
    existing = {tag.name: tag for tag in result.scalars().all()}

    tags: list[Tag] = []
    for name in wanted:
        tag = existing.get(name)
        if tag is None:
            tag = Tag(user_id=user_id, name=name)
            db.add(tag)
        tags.append(tag)

    await db.flush()  # đẩy tag mới xuống DB để có id (chưa commit)
    return tags


async def list_tags(db: AsyncSession, user_id: int) -> list[Tag]:
    """Liệt kê toàn bộ tag của user, theo thứ tự tên."""
    result = await db.execute(
        select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
    )
    return list(result.scalars().all())


async def get_tag(db: AsyncSession, user_id: int, tag_id: int) -> Tag | None:
    """Lấy một tag của user. None nếu không có hoặc không thuộc user này."""
    result = await db.execute(
        select(Tag).where(Tag.id == tag_id, Tag.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def delete_tag(db: AsyncSession, tag: Tag) -> None:
    """Xóa một tag. Nhờ ondelete=CASCADE ở note_tags, mọi liên kết tự gỡ theo."""
    await db.delete(tag)
    await db.commit()
