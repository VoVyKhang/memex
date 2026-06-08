# 🧠 memex — AI Second Brain

Backend FastAPI cho một "second brain" có AI: lưu note/PDF/link, chat RAG hỏi đáp
trên toàn bộ kiến thức của bạn, kèm Graph View kiểu Obsidian.

> Dự án học **FastAPI + Python** qua một sản phẩm thật.

## 🛠 Tech stack

- **FastAPI** + Uvicorn + Pydantic
- **uv** — quản lý Python version & dependency
- PostgreSQL + pgvector, SQLAlchemy async + Alembic *(sắp tới)*
- Groq + Llama 3 (LLM), Gemini embeddings *(sắp tới)*

## 📂 Cấu trúc

```
app/
├── main.py        # khởi tạo FastAPI app, gắn router
├── core/          # config, settings, hạ tầng dùng chung
├── routers/       # tầng HTTP: URL -> handler
├── schemas/       # Pydantic models: hình dạng dữ liệu vào/ra API
├── models/        # SQLAlchemy models: bảng trong database
└── services/      # business logic: gọi DB, gọi AI
```

## 🚀 Chạy dự án

Cần [uv](https://docs.astral.sh/uv/) đã cài sẵn.

```bash
# Cài dependency (tự tạo .venv, tự tải Python 3.12)
uv sync

# Chạy dev server (tự reload khi đổi code)
uv run uvicorn app.main:app --reload
```

Mở:
- http://localhost:8000/ — endpoint gốc
- http://localhost:8000/health — health check
- http://localhost:8000/docs — Swagger UI (tài liệu API tương tác)

## ⚙️ Cấu hình

```bash
cp .env.example .env   # rồi điền giá trị thật
```
