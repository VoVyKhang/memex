# Dockerfile — "bản thiết kế" để đóng gói app FastAPI thành một image.
# Mỗi dòng là một bước; Docker chạy lần lượt từ trên xuống.

# 1. Bắt đầu từ một image có sẵn Python 3.12 (bản slim = nhẹ).
FROM python:3.12-slim

# 2. Cài uv bằng cách copy binary từ image chính thức của uv (cách nhanh & gọn).
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 3. Thư mục làm việc bên trong container.
WORKDIR /app

# 4. Copy trước file khai báo dependency rồi cài — để Docker CACHE lớp này.
#    Nếu code đổi nhưng dependency không đổi, Docker dùng lại cache -> build nhanh.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# 5. Giờ mới copy toàn bộ source code vào.
COPY . .

# 6. Cài nốt chính project (sau khi đã có code).
RUN uv sync --frozen --no-dev

# 7. Báo rằng container sẽ lắng nghe cổng 8000 (chỉ mang tính tài liệu).
EXPOSE 8000

# 8. Lệnh chạy khi container khởi động.
#    --host 0.0.0.0 BẮT BUỘC trong container (không phải 127.0.0.1) để
#    bên ngoài container truy cập được vào.
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
