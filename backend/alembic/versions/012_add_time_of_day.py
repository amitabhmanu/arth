"""add time of day

Revision ID: 012_add_time_of_day
Revises: 011_add_memories
Create Date: 2025-01-22 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '012_add_time_of_day'
down_revision = '011_add_memories'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create time_of_day table
    op.create_table(
        'time_of_day',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('current_phase', sa.String(20), nullable=False, server_default='morning'),  # 'morning', 'afternoon', 'evening', 'night'
        sa.Column('day_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('phase_number', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('phase_started_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('activities_in_phase', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_time_of_day_session_id', 'time_of_day', ['session_id'], unique=True)
    op.create_index('idx_time_of_day_current_phase', 'time_of_day', ['current_phase'])


def downgrade() -> None:
    op.drop_index('idx_time_of_day_current_phase', table_name='time_of_day')
    op.drop_index('idx_time_of_day_session_id', table_name='time_of_day')
    op.drop_table('time_of_day')

