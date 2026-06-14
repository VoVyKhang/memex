"""Cấu hình tập trung cho toàn app.

Tất cả config (đặc biệt là secret) được gom vào một class Settings duy nhất,
tự đọc từ file .env và được Pydantic validate kiểu dữ liệu khi app khởi động.
Mọi nơi cần config chỉ việc: from app.core.config import settings
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Toàn bộ cấu hình của ứng dụng.

    Mỗi thuộc tính tương ứng một biến trong file .env (không phân biệt hoa/thường).
    - Có giá trị mặc định  -> không bắt buộc khai báo trong .env.
    - Không có mặc định     -> BẮT BUỘC, thiếu là app báo lỗi ngay lúc start.
    """

    # model_config khai báo cách BaseSettings hoạt động.
    model_config = SettingsConfigDict(
        env_file=".env",          # đọc biến từ file .env
        env_file_encoding="utf-8",
        case_sensitive=False,     # DEBUG trong .env khớp với debug ở đây
        extra="ignore",           # biến lạ trong .env thì bỏ qua, không lỗi
    )

    # --- App ---
    app_name: str = "memex"
    debug: bool = False
    version: str = "0.1.0"

    # --- Database ---
    # Bắt buộc: thiếu trong .env là app báo lỗi ngay khi khởi động.
    database_url: str

    # --- Redis (cache / queue) ---
    redis_url: str | None = None

    # --- Auth (JWT) ---
    jwt_secret: str                              # bắt buộc: khóa ký token
    jwt_algorithm: str = "HS256"                 # thuật toán ký
    access_token_expire_minutes: int = 15        # access token sống 15 phút
    refresh_token_expire_days: int = 7           # refresh token sống 7 ngày

    # --- File upload ---
    upload_dir: str = "uploads"          # thư mục lưu file (tương đối với backend/)
    max_upload_mb: int = 10              # giới hạn dung lượng mỗi file

    # --- AI (Sprint 3 sẽ dùng) ---
    groq_api_key: str | None = None
    gemini_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Trả về instance Settings, dùng chung toàn app (cache lại 1 lần duy nhất).

    @lru_cache đảm bảo file .env chỉ được đọc một lần thay vì mỗi lần gọi.
    Dùng hàm (thay vì biến global) cũng giúp dễ override khi viết test sau này.
    """
    return Settings()


# Instance dùng nhanh ở những chỗ không cần dependency injection.
settings = get_settings()
