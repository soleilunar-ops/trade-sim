"""add career_level to task_layouts

Revision ID: a1b2c3d4e5f6
Revises: db7bc4b0cc40
Create Date: 2026-03-12
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, None] = 'db7bc4b0cc40'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Add career_level column
    op.add_column('task_layouts', sa.Column('career_level', sa.String(length=20), nullable=True))

    # 2. Drop old unique constraint on task_id only
    op.drop_constraint('task_layouts_task_id_key', 'task_layouts', type_='unique')

    # 3. Create new unique constraint on (task_id, career_level)
    op.create_unique_constraint('uq_task_layouts_task_career', 'task_layouts', ['task_id', 'career_level'])


def downgrade() -> None:
    # 1. Drop composite unique constraint
    op.drop_constraint('uq_task_layouts_task_career', 'task_layouts', type_='unique')

    # 2. Drop career_level column
    op.drop_column('task_layouts', 'career_level')

    # 3. Restore original unique constraint on task_id only
    op.create_unique_constraint('task_layouts_task_id_key', 'task_layouts', ['task_id'])
