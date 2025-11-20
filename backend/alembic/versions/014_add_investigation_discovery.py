"""add investigation discovery

Revision ID: 014_add_investigation_discovery
Revises: 013_add_npc_schedules
Create Date: 2025-01-22 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '014_add_investigation_discovery'
down_revision = ('013_add_npc_schedules', '8e661b0e6735')
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add discovery fields to philosophical_investigations table
    op.add_column('philosophical_investigations', sa.Column('discovery_context', postgresql.JSONB, nullable=False, server_default='{}'))
    op.add_column('philosophical_investigations', sa.Column('discovery_hints_received', postgresql.JSONB, nullable=False, server_default='[]'))
    
    # Create investigation_discoveries table
    op.create_table(
        'investigation_discoveries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('investigation_id', sa.String(100), nullable=False),
        sa.Column('discovery_type', sa.String(50), nullable=False),  # 'hint', 'attempt', 'clue', 'observation'
        sa.Column('discovery_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('hint_level', sa.String(20), nullable=True),  # 'subtle', 'moderate', 'explicit' for hints
        sa.Column('was_successful', sa.Boolean(), nullable=True),  # True if this led to discovery
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_investigation_discoveries_session_id', 'investigation_discoveries', ['session_id'])
    op.create_index('idx_investigation_discoveries_investigation_id', 'investigation_discoveries', ['investigation_id'])
    op.create_index('idx_investigation_discoveries_type', 'investigation_discoveries', ['discovery_type'])
    op.create_index('idx_investigation_discoveries_created_at', 'investigation_discoveries', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})


def downgrade() -> None:
    op.drop_index('idx_investigation_discoveries_created_at', table_name='investigation_discoveries')
    op.drop_index('idx_investigation_discoveries_type', table_name='investigation_discoveries')
    op.drop_index('idx_investigation_discoveries_investigation_id', table_name='investigation_discoveries')
    op.drop_index('idx_investigation_discoveries_session_id', table_name='investigation_discoveries')
    op.drop_table('investigation_discoveries')
    op.drop_column('philosophical_investigations', 'discovery_hints_received')
    op.drop_column('philosophical_investigations', 'discovery_context')

