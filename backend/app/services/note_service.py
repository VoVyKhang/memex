"""Business logic cho Note (CRUD + filter theo tag + full-text search).

Nguyên tắc bảo mật xuyên suốt: MỌI truy vấn đều lọc theo user_id, để một user
không bao giờ đọc/sửa/xóa/tìm được note của người khác.
"""

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.note import Note, note_tags
from app.models.tag import Tag
from app.schemas.note import NoteCreate, NoteSearchResult, NoteUpdate
from app.services import tag_service


async def get_note(db: AsyncSession, user_id: int, note_id: int) -> Note | None:
    """Lấy một note của user (kèm tags). None nếu không có / không thuộc user này."""
    result = await db.execute(
        select(Note).where(Note.id == note_id, Note.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def create_note(db: AsyncSession, user_id: int, data: NoteCreate) -> Note:
    """Tạo note mới gắn với user_id, kèm tags (tự tạo tag chưa có)."""
    note = Note(user_id=user_id, title=data.title, content=data.content)
    note.tags = await tag_service.get_or_create_tags(db, user_id, data.tags)
    db.add(note)
    await db.commit()
    # Lấy lại qua SELECT để tags được nạp (lazy="selectin") và có id/timestamps.
    return await get_note(db, user_id, note.id)


async def update_note(
    db: AsyncSession, user_id: int, note: Note, data: NoteUpdate
) -> Note:
    """Cập nhật một phần một note đã xác thực chủ sở hữu.

    exclude_unset=True: chỉ đụng tới field client THỰC SỰ gửi. `tags` xử lý riêng
    vì cần convert tên -> object Tag và thay thế toàn bộ danh sách.
    """
    fields = data.model_dump(exclude_unset=True)
    if "tags" in fields:
        note.tags = await tag_service.get_or_create_tags(
            db, user_id, fields.pop("tags")
        )
    for field, value in fields.items():
        setattr(note, field, value)
    await db.commit()
    return await get_note(db, user_id, note.id)


async def delete_note(db: AsyncSession, note: Note) -> None:
    """Xóa một note đã xác thực chủ sở hữu (liên kết note_tags tự gỡ nhờ CASCADE)."""
    await db.delete(note)
    await db.commit()


async def list_notes(
    db: AsyncSession,
    user_id: int,
    limit: int,
    cursor: int | None,
    tag: str | None = None,
) -> tuple[list[Note], int | None]:
    """Liệt kê note của user theo trang (cursor), tùy chọn lọc theo tên tag.

    Sắp xếp id giảm dần (note mới nhất trước). 'cursor' = id note cuối trang trước;
    lấy các note có id NHỎ HƠN cursor. Lấy dư 1 bản ghi (limit + 1) để biết còn
    trang sau không. Trả về: (notes của trang này, next_cursor hoặc None).
    """
    query = select(Note).where(Note.user_id == user_id)

    if tag is not None:
        # JOIN qua bảng nối tới tags, lọc theo tên tag (đã chuẩn hóa thường).
        query = (
            query.join(note_tags, note_tags.c.note_id == Note.id)
            .join(Tag, Tag.id == note_tags.c.tag_id)
            .where(Tag.user_id == user_id, Tag.name == tag.strip().lower())
        )

    if cursor is not None:
        query = query.where(Note.id < cursor)
    query = query.order_by(Note.id.desc()).limit(limit + 1)

    result = await db.execute(query)
    notes = list(result.scalars().all())

    next_cursor: int | None = None
    if len(notes) > limit:
        notes = notes[:limit]
        next_cursor = notes[-1].id
    return notes, next_cursor


async def search_notes(
    db: AsyncSession, user_id: int, q: str, limit: int
) -> list[NoteSearchResult]:
    """Full-text search trong note của user, trả kết quả kèm snippet bôi đậm.

    Dùng cột tsvector `search_vector` (sinh tự động + GIN index) của Postgres:
    - websearch_to_tsquery: hiểu cú pháp tìm kiếm tự nhiên ("foo bar", -loại trừ).
    - @@ : toán tử "khớp" giữa tsvector và tsquery.
    - ts_rank: điểm liên quan để sắp xếp.
    - ts_headline: cắt đoạn quanh từ khóa và bọc <b>...</b>.
    Viết bằng SQL thô (text) vì các hàm tsvector chưa tiện diễn đạt qua ORM.
    """
    sql = text(
        """
        SELECT id, title,
               ts_headline('english', content,
                           websearch_to_tsquery('english', :q),
                           'StartSel=<b>, StopSel=</b>, MaxFragments=2') AS headline,
               ts_rank(search_vector, websearch_to_tsquery('english', :q)) AS rank
        FROM notes
        WHERE user_id = :user_id
          AND search_vector @@ websearch_to_tsquery('english', :q)
        ORDER BY rank DESC
        LIMIT :limit
        """
    )
    result = await db.execute(
        sql, {"q": q, "user_id": user_id, "limit": limit}
    )
    return [NoteSearchResult(**row) for row in result.mappings()]
