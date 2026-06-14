"""Router cho Notes: CRUD đầy đủ + filter theo tag + full-text search.

Mỗi user chỉ thao tác trên note của mình. Cả router yêu cầu đăng nhập.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.note import Note
from app.models.user import User
from app.schemas.note import (
    NoteCreate,
    NoteListResponse,
    NoteResponse,
    NoteSearchResult,
    NoteUpdate,
)
from app.services import note_service

router = APIRouter(prefix="/notes", tags=["notes"])


async def _get_owned_note(note_id: int, db: AsyncSession, user: User) -> Note:
    """Lấy note của user hiện tại, hoặc 404 nếu không có / không thuộc về họ.

    Trả 404 (không phải 403) cho cả "không tồn tại" lẫn "của người khác" -> không
    tiết lộ note nào tồn tại. Dùng chung cho get/update/delete.
    """
    note = await note_service.get_note(db, user.id, note_id)
    if note is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy note"
        )
    return note


@router.post("", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    data: NoteCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Note:
    """Tạo note mới cho user đang đăng nhập (kèm tags, tag chưa có sẽ tự tạo)."""
    return await note_service.create_note(db, user.id, data)


@router.get("", response_model=NoteListResponse)
async def list_notes(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    limit: int = Query(default=20, ge=1, le=100),
    cursor: int | None = Query(default=None),
    tag: str | None = Query(default=None, description="Lọc note theo tên tag"),
) -> NoteListResponse:
    """Liệt kê note của user theo trang (note mới nhất trước), tùy chọn lọc theo tag.

    Lần đầu gọi không cần cursor. Phản hồi kèm next_cursor; muốn trang sau thì
    gọi lại với ?cursor=<next_cursor>. next_cursor = null nghĩa là đã hết.
    """
    notes, next_cursor = await note_service.list_notes(
        db, user.id, limit, cursor, tag
    )
    return NoteListResponse(items=notes, next_cursor=next_cursor)


# CHÚ Ý thứ tự: khai báo /notes/search TRƯỚC /notes/{note_id}. Nếu đảo lại,
# "search" có thể bị hiểu là note_id và route động nuốt mất route tĩnh.
@router.get("/search", response_model=list[NoteSearchResult])
async def search_notes(
    q: str = Query(min_length=1, description="Từ khóa tìm kiếm"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[NoteSearchResult]:
    """Full-text search trong note của user, trả snippet có bôi đậm từ khóa."""
    return await note_service.search_notes(db, user.id, q, limit)


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Note:
    """Lấy một note theo id (phải thuộc về user đang đăng nhập)."""
    return await _get_owned_note(note_id, db, user)


@router.patch("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int,
    data: NoteUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Note:
    """Cập nhật một phần một note (chỉ gửi field muốn đổi)."""
    note = await _get_owned_note(note_id, db, user)
    return await note_service.update_note(db, user.id, note, data)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    """Xóa một note (phải thuộc về user đang đăng nhập)."""
    note = await _get_owned_note(note_id, db, user)
    await note_service.delete_note(db, note)
