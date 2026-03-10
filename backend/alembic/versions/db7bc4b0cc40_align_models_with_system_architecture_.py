"""align models with system architecture original design

Revision ID: db7bc4b0cc40
Revises: 1957d6a1bc16
Create Date: 2026-03-10 03:03:45.700562

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'db7bc4b0cc40'
down_revision: Union[str, None] = '1957d6a1bc16'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ===== tasks: rename columns + add new ones =====
    # Rename existing columns
    op.alter_column('tasks', 'chain_group', new_column_name='chain', existing_type=sa.String(50))
    op.alter_column('tasks', 'chain', type_=sa.String(100), existing_type=sa.String(50), nullable=True)
    # Fill NULL chain values before making NOT NULL
    op.execute("UPDATE tasks SET chain = 'unknown' WHERE chain IS NULL")
    op.alter_column('tasks', 'chain', nullable=False, existing_type=sa.String(100))

    op.alter_column('tasks', 'task_order', new_column_name='part_order', existing_type=sa.Integer())
    op.alter_column('tasks', 'part_order', nullable=False, existing_type=sa.Integer())

    # Replace estimated_minutes with est_time_min/max
    op.drop_column('tasks', 'estimated_minutes')
    op.add_column('tasks', sa.Column('est_time_min', sa.Integer(), nullable=True))
    op.add_column('tasks', sa.Column('est_time_max', sa.Integer(), nullable=True))

    # Add new columns
    op.add_column('tasks', sa.Column('name_detail', sa.String(length=300), nullable=True))
    op.add_column('tasks', sa.Column('chain_order', sa.Integer(), server_default='0', nullable=False))
    op.add_column('tasks', sa.Column('tier_diff', sa.String(length=10), server_default='none', nullable=False))
    op.add_column('tasks', sa.Column('year_diff', sa.String(length=10), server_default='none', nullable=False))
    op.add_column('tasks', sa.Column('modification', sa.String(length=30), nullable=True))
    op.add_column('tasks', sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False))

    # Update index
    op.drop_index('ix_tasks_chain_group', table_name='tasks')
    op.create_index('ix_tasks_chain', 'tasks', ['chain'], unique=False)

    # ===== chains: rename chain_type → flow_type, add est_time_hours =====
    op.alter_column('chains', 'chain_type', new_column_name='flow_type', existing_type=sa.String(20))
    op.add_column('chains', sa.Column('est_time_hours', sa.Numeric(precision=3, scale=1), nullable=True))

    # ===== chain_tasks: add is_integrated =====
    op.add_column('chain_tasks', sa.Column('is_integrated', sa.Boolean(), server_default='false', nullable=False))

    # ===== sub_tasks: rename task_id → parent_task_id, add est_time_min/max =====
    op.alter_column('sub_tasks', 'task_id', new_column_name='parent_task_id', existing_type=sa.String(50))
    # Foreign key: drop old, create new
    op.drop_constraint('sub_tasks_task_id_fkey', 'sub_tasks', type_='foreignkey')
    op.create_foreign_key('sub_tasks_parent_task_id_fkey', 'sub_tasks', 'tasks', ['parent_task_id'], ['id'], ondelete='CASCADE')
    op.add_column('sub_tasks', sa.Column('est_time_min', sa.Integer(), nullable=True))
    op.add_column('sub_tasks', sa.Column('est_time_max', sa.Integer(), nullable=True))
    op.alter_column('sub_tasks', 'sub_order', nullable=False, existing_type=sa.Integer())

    # ===== task_fields: add calculation, section, unique constraint =====
    op.add_column('task_fields', sa.Column('calculation', sa.String(length=500), nullable=True))
    op.add_column('task_fields', sa.Column('section', sa.String(length=100), nullable=True))
    op.create_unique_constraint('uq_task_fields_task_field_key', 'task_fields', ['task_id', 'field_key'])

    # ===== task_field_mappings: rename highlight → highlight_color, add unique =====
    op.drop_column('task_field_mappings', 'highlight')
    op.add_column('task_field_mappings', sa.Column('highlight_color', sa.String(length=20), server_default='yellow', nullable=False))
    op.create_unique_constraint('uq_task_field_mappings_task_field_key', 'task_field_mappings', ['task_id', 'field_key'])

    # ===== task_data_flows: rename columns, add constraints =====
    op.alter_column('task_data_flows', 'task_id', new_column_name='from_task_id', existing_type=sa.String(50))
    op.alter_column('task_data_flows', 'source_task_id', new_column_name='to_task_id', existing_type=sa.String(50))
    op.add_column('task_data_flows', sa.Column('description', sa.Text(), nullable=True))
    # Foreign keys: drop old, create new
    op.drop_constraint('task_data_flows_task_id_fkey', 'task_data_flows', type_='foreignkey')
    op.drop_constraint('task_data_flows_source_task_id_fkey', 'task_data_flows', type_='foreignkey')
    op.create_foreign_key('task_data_flows_from_task_id_fkey', 'task_data_flows', 'tasks', ['from_task_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('task_data_flows_to_task_id_fkey', 'task_data_flows', 'tasks', ['to_task_id'], ['id'])
    # Index + constraints
    op.drop_index('ix_task_data_flows_task_id', table_name='task_data_flows')
    op.create_index('ix_task_data_flows_from_task_id', 'task_data_flows', ['from_task_id'], unique=False)
    op.create_unique_constraint('uq_task_data_flows_from_to', 'task_data_flows', ['from_task_id', 'to_task_id'])
    op.create_check_constraint('ck_mapping_type', 'task_data_flows', "mapping_type IN ('reference','compare','auto_fill','context')")

    # ===== scenarios: add new columns, change scenario_text type =====
    op.add_column('scenarios', sa.Column('sub_task_id', sa.String(length=50), nullable=True))
    op.add_column('scenarios', sa.Column('industry', sa.String(length=50), nullable=True))
    op.add_column('scenarios', sa.Column('situation_from', sa.String(length=50), nullable=True))
    op.add_column('scenarios', sa.Column('time_pressure', sa.Boolean(), server_default='false', nullable=False))
    op.add_column('scenarios', sa.Column('difficulty', sa.Integer(), server_default='1', nullable=False))
    op.add_column('scenarios', sa.Column('version', sa.String(length=10), server_default='1.0', nullable=False))
    op.alter_column('scenarios', 'scenario_text',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               type_=sa.Text(),
               nullable=False,
               existing_nullable=True,
               postgresql_using="scenario_text::text")
    op.create_foreign_key('scenarios_sub_task_id_fkey', 'scenarios', 'sub_tasks', ['sub_task_id'], ['id'])

    # ===== trade_sessions: add new columns =====
    op.add_column('trade_sessions', sa.Column('session_type', sa.String(length=20), server_default='individual', nullable=False))
    op.add_column('trade_sessions', sa.Column('draft_task_id', sa.String(length=50), nullable=True))
    op.add_column('trade_sessions', sa.Column('draft_updated_at', sa.DateTime(), nullable=True))

    # ===== task_results: rename columns, add sub_task_id =====
    op.alter_column('task_results', 'final_grade', new_column_name='grade', existing_type=sa.String(5))
    op.alter_column('task_results', 'auto_score', new_column_name='score_auto', existing_type=postgresql.JSONB())
    op.alter_column('task_results', 'rule_score', new_column_name='score_rule', existing_type=postgresql.JSONB())
    op.alter_column('task_results', 'ai_score', new_column_name='score_ai', existing_type=postgresql.JSONB())
    op.add_column('task_results', sa.Column('sub_task_id', sa.String(length=50), nullable=True))
    op.alter_column('task_results', 'submitted_data',
               existing_type=postgresql.JSONB(astext_type=sa.Text()),
               nullable=False)
    op.create_foreign_key('task_results_sub_task_id_fkey', 'task_results', 'sub_tasks', ['sub_task_id'], ['id'])

    # ===== external_data_cache: add unique constraint, expires_at NOT NULL =====
    op.alter_column('external_data_cache', 'expires_at',
               existing_type=postgresql.TIMESTAMP(),
               nullable=False,
               server_default=sa.text("now() + interval '1 day'"))
    op.create_unique_constraint('uq_external_data_type_key', 'external_data_cache', ['data_type', 'data_key'])

    # ===== portfolio_settings: replace columns with sections =====
    op.add_column('portfolio_settings', sa.Column('sections', postgresql.JSONB(astext_type=sa.Text()), server_default='[{"type":"summary","title":"업무 경험 요약"},{"type":"task_list","title":"수행한 업무 목록","show_grade":true},{"type":"best_works","title":"우수 결과물","max_items":3},{"type":"skill_radar","title":"역량 분포"}]', nullable=False))
    op.drop_column('portfolio_settings', 'display_options')
    op.drop_column('portfolio_settings', 'selected_tasks')


def downgrade() -> None:
    # portfolio_settings
    op.add_column('portfolio_settings', sa.Column('selected_tasks', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.add_column('portfolio_settings', sa.Column('display_options', postgresql.JSONB(astext_type=sa.Text()), nullable=True))
    op.drop_column('portfolio_settings', 'sections')

    # external_data_cache
    op.drop_constraint('uq_external_data_type_key', 'external_data_cache', type_='unique')
    op.alter_column('external_data_cache', 'expires_at', existing_type=postgresql.TIMESTAMP(), nullable=True)

    # task_results
    op.drop_constraint('task_results_sub_task_id_fkey', 'task_results', type_='foreignkey')
    op.alter_column('task_results', 'submitted_data', existing_type=postgresql.JSONB(), nullable=True)
    op.drop_column('task_results', 'sub_task_id')
    op.alter_column('task_results', 'score_ai', new_column_name='ai_score', existing_type=postgresql.JSONB())
    op.alter_column('task_results', 'score_rule', new_column_name='rule_score', existing_type=postgresql.JSONB())
    op.alter_column('task_results', 'score_auto', new_column_name='auto_score', existing_type=postgresql.JSONB())
    op.alter_column('task_results', 'grade', new_column_name='final_grade', existing_type=sa.String(5))

    # trade_sessions
    op.drop_column('trade_sessions', 'draft_updated_at')
    op.drop_column('trade_sessions', 'draft_task_id')
    op.drop_column('trade_sessions', 'session_type')

    # scenarios
    op.drop_constraint('scenarios_sub_task_id_fkey', 'scenarios', type_='foreignkey')
    op.alter_column('scenarios', 'scenario_text', existing_type=sa.Text(), type_=postgresql.JSONB(), nullable=True)
    op.drop_column('scenarios', 'version')
    op.drop_column('scenarios', 'difficulty')
    op.drop_column('scenarios', 'time_pressure')
    op.drop_column('scenarios', 'situation_from')
    op.drop_column('scenarios', 'industry')
    op.drop_column('scenarios', 'sub_task_id')

    # task_data_flows
    op.drop_constraint('ck_mapping_type', 'task_data_flows', type_='check')
    op.drop_constraint('uq_task_data_flows_from_to', 'task_data_flows', type_='unique')
    op.drop_index('ix_task_data_flows_from_task_id', table_name='task_data_flows')
    op.drop_constraint('task_data_flows_to_task_id_fkey', 'task_data_flows', type_='foreignkey')
    op.drop_constraint('task_data_flows_from_task_id_fkey', 'task_data_flows', type_='foreignkey')
    op.create_foreign_key('task_data_flows_source_task_id_fkey', 'task_data_flows', 'tasks', ['to_task_id'], ['id'])
    op.create_foreign_key('task_data_flows_task_id_fkey', 'task_data_flows', 'tasks', ['from_task_id'], ['id'], ondelete='CASCADE')
    op.create_index('ix_task_data_flows_task_id', 'task_data_flows', ['from_task_id'], unique=False)
    op.drop_column('task_data_flows', 'description')
    op.alter_column('task_data_flows', 'to_task_id', new_column_name='source_task_id', existing_type=sa.String(50))
    op.alter_column('task_data_flows', 'from_task_id', new_column_name='task_id', existing_type=sa.String(50))

    # task_field_mappings
    op.drop_constraint('uq_task_field_mappings_task_field_key', 'task_field_mappings', type_='unique')
    op.drop_column('task_field_mappings', 'highlight_color')
    op.add_column('task_field_mappings', sa.Column('highlight', sa.BOOLEAN(), server_default='true', nullable=False))

    # task_fields
    op.drop_constraint('uq_task_fields_task_field_key', 'task_fields', type_='unique')
    op.drop_column('task_fields', 'section')
    op.drop_column('task_fields', 'calculation')

    # sub_tasks
    op.drop_constraint('sub_tasks_parent_task_id_fkey', 'sub_tasks', type_='foreignkey')
    op.alter_column('sub_tasks', 'parent_task_id', new_column_name='task_id', existing_type=sa.String(50))
    op.create_foreign_key('sub_tasks_task_id_fkey', 'sub_tasks', 'tasks', ['task_id'], ['id'], ondelete='CASCADE')
    op.drop_column('sub_tasks', 'est_time_max')
    op.drop_column('sub_tasks', 'est_time_min')

    # chain_tasks
    op.drop_column('chain_tasks', 'is_integrated')

    # chains
    op.alter_column('chains', 'flow_type', new_column_name='chain_type', existing_type=sa.String(20))
    op.drop_column('chains', 'est_time_hours')

    # tasks
    op.drop_index('ix_tasks_chain', table_name='tasks')
    op.drop_column('tasks', 'created_at')
    op.drop_column('tasks', 'modification')
    op.drop_column('tasks', 'year_diff')
    op.drop_column('tasks', 'tier_diff')
    op.drop_column('tasks', 'est_time_max')
    op.drop_column('tasks', 'est_time_min')
    op.drop_column('tasks', 'name_detail')
    op.add_column('tasks', sa.Column('estimated_minutes', sa.Integer(), server_default='30', nullable=False))
    op.alter_column('tasks', 'part_order', new_column_name='task_order', existing_type=sa.Integer())
    op.alter_column('tasks', 'chain', new_column_name='chain_group', type_=sa.String(50), existing_type=sa.String(100), nullable=True)
    op.drop_column('tasks', 'chain_order')
    op.create_index('ix_tasks_chain_group', 'tasks', ['chain_group'], unique=False)
