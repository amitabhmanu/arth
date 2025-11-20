"""add philosophical investigations

Revision ID: 008_philosophical_investigations
Revises: 007_npcs_lens
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '008_philosophical_investigations'
down_revision = '007_npcs_lens'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create philosophical_investigations table
    op.create_table(
        'philosophical_investigations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('investigation_id', sa.String(100), nullable=False),
        sa.Column('current_stage', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('discovered_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('player_insights', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_philosophical_investigations_session_id', 'philosophical_investigations', ['session_id'])
    op.create_index('idx_philosophical_investigations_investigation_id', 'philosophical_investigations', ['investigation_id'])
    op.create_index('idx_philosophical_investigations_discovered_at', 'philosophical_investigations', ['discovered_at'])
    op.create_index('idx_philosophical_investigations_completed_at', 'philosophical_investigations', ['completed_at'])

    # Create investigation_progress table
    op.create_table(
        'investigation_progress',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('investigation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('stage_number', sa.Integer(), nullable=False),
        sa.Column('player_responses', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('mentor_perspectives_viewed', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['investigation_id'], ['philosophical_investigations.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_investigation_progress_investigation_id', 'investigation_progress', ['investigation_id'])
    op.create_index('idx_investigation_progress_stage_number', 'investigation_progress', ['stage_number'])


def downgrade() -> None:
    op.drop_index('idx_investigation_progress_stage_number', table_name='investigation_progress')
    op.drop_index('idx_investigation_progress_investigation_id', table_name='investigation_progress')
    op.drop_table('investigation_progress')
    
    op.drop_index('idx_philosophical_investigations_completed_at', table_name='philosophical_investigations')
    op.drop_index('idx_philosophical_investigations_discovered_at', table_name='philosophical_investigations')
    op.drop_index('idx_philosophical_investigations_investigation_id', table_name='philosophical_investigations')
    op.drop_index('idx_philosophical_investigations_session_id', table_name='philosophical_investigations')
    op.drop_table('philosophical_investigations')

