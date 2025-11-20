"""add npc schedules

Revision ID: 013_add_npc_schedules
Revises: 012_add_time_of_day
Create Date: 2025-01-22 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '013_add_npc_schedules'
down_revision = '012_add_time_of_day'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create npc_schedules table
    op.create_table(
        'npc_schedules',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('npc_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('routine', postgresql.JSONB, nullable=False, server_default='{}'),  # Schedule for each phase
        sa.Column('current_location', sa.String(100), nullable=True),  # Current region_id:location_id
        sa.Column('current_phase', sa.String(20), nullable=False, server_default='morning'),
        sa.Column('last_updated', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['npc_id'], ['npcs.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_npc_schedules_session_id', 'npc_schedules', ['session_id'])
    op.create_index('idx_npc_schedules_npc_id', 'npc_schedules', ['npc_id'])
    op.create_index('idx_npc_schedules_current_phase', 'npc_schedules', ['current_phase'])


def downgrade() -> None:
    op.drop_index('idx_npc_schedules_current_phase', table_name='npc_schedules')
    op.drop_index('idx_npc_schedules_npc_id', table_name='npc_schedules')
    op.drop_index('idx_npc_schedules_session_id', table_name='npc_schedules')
    op.drop_table('npc_schedules')

