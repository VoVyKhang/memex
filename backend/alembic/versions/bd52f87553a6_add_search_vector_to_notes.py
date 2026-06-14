"""add search_vector to notes

Revision ID: bd52f87553a6
Revises: 64acfe675961
Create Date: 2026-06-14 22:42:28.360839

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bd52f87553a6'
down_revision: Union[str, Sequence[str], None] = '64acfe675961'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Thêm cột tsvector tự sinh + GIN index để full-text search.

    - GENERATED ALWAYS AS ... STORED: Postgres TỰ tính lại search_vector mỗi khi
      title/content đổi -> không cần trigger, không cần app tự cập nhật.
    - coalesce(...,''): tránh NULL làm hỏng phép nối chuỗi.
    - GIN index: cấu trúc index tối ưu cho tsvector, giúp tìm kiếm rất nhanh.
    """
    op.execute(
        """
        ALTER TABLE notes
        ADD COLUMN search_vector tsvector
        GENERATED ALWAYS AS (
            to_tsvector('english',
                coalesce(title, '') || ' ' || coalesce(content, ''))
        ) STORED
        """
    )
    op.execute(
        "CREATE INDEX ix_notes_search_vector ON notes USING GIN (search_vector)"
    )


def downgrade() -> None:
    """Gỡ index + cột (thứ tự ngược lại upgrade)."""
    op.execute("DROP INDEX IF EXISTS ix_notes_search_vector")
    op.execute("ALTER TABLE notes DROP COLUMN IF EXISTS search_vector")
