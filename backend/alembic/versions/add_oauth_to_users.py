"""add oauth columns to users

Revision ID: a3f7c9d01234
Revises: add_career_level_to_task_layouts
Create Date: 2026-03-13 17:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = 'a3f7c9d01234'
down_revision: Union[str, None] = 'a1b2c3d4e5f6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('users', sa.Column('oauth_provider', sa.String(20), nullable=True))
    op.add_column('users', sa.Column('oauth_id', sa.String(200), nullable=True))
    op.alter_column('users', 'password_hash', existing_type=sa.String(255), nullable=True)
    op.create_unique_constraint('uq_users_oauth', 'users', ['oauth_provider', 'oauth_id'])


def downgrade() -> None:
    op.drop_constraint('uq_users_oauth', 'users', type_='unique')
    op.alter_column('users', 'password_hash', existing_type=sa.String(255), nullable=False)
    op.drop_column('users', 'oauth_id')
    op.drop_column('users', 'oauth_provider')
