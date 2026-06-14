"""Router upload file. Yêu cầu đăng nhập."""

from fastapi import APIRouter, Depends, UploadFile
from fastapi import File as FastAPIFile

from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.upload import UploadResponse
from app.services import upload_service

router = APIRouter(tags=["upload"])


@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    user: User = Depends(get_current_user),
) -> dict:
    """Nhận một file (PDF / ảnh / markdown), validate rồi lưu, trả về URL.

    Gửi dưới dạng multipart/form-data với field tên 'file'.
    """
    return await upload_service.save_upload(file)
