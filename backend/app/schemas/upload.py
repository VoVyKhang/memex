"""Schema cho kết quả upload file."""

from pydantic import BaseModel


class UploadResponse(BaseModel):
    """Thông tin file vừa upload, trả về để client đính vào note."""

    filename: str | None  # tên gốc do người dùng đặt (có thể None)
    url: str              # đường dẫn truy cập file, vd: /uploads/abc123.pdf
    size: int             # dung lượng (byte)
    content_type: str | None
