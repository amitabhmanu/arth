"""add replayability features

Revision ID: 015_add_replayability
Revises: 014_add_investigation_discovery
Create Date: 2025-01-22 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '015_add_replayability'
down_revision = ('014_add_investigation_discovery', '8e661b0e6735')
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add replayability fields to game_sessions table
    op.add_column('game_sessions', sa.Column('game_mode', sa.String(50), nullable=False, server_default='normal'))
    op.add_column('game_sessions', sa.Column('challenge_mode', sa.String(50), nullable=True))
    op.add_column('game_sessions', sa.Column('source_session_id', postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column('game_sessions', sa.Column('selected_path', sa.String(50), nullable=True))
    op.add_column('game_sessions', sa.Column('ng_plus_bonuses', postgresql.JSONB, nullable=False, server_default='{}'))
    
    # Add foreign key constraint for source_session_id
    op.create_foreign_key(
        'fk_game_sessions_source_session',
        'game_sessions', 'game_sessions',
        ['source_session_id'], ['id'],
        ondelete='SET NULL'
    )
    
    # Add indexes
    op.create_index('idx_game_sessions_game_mode', 'game_sessions', ['game_mode'])
    op.create_index('idx_game_sessions_challenge_mode', 'game_sessions', ['challenge_mode'])
    op.create_index('idx_game_sessions_source_session', 'game_sessions', ['source_session_id'])


def downgrade() -> None:
    op.drop_index('idx_game_sessions_source_session', table_name='game_sessions')
    op.drop_index('idx_game_sessions_challenge_mode', table_name='game_sessions')
    op.drop_index('idx_game_sessions_game_mode', table_name='game_sessions')
    op.drop_constraint('fk_game_sessions_source_session', 'game_sessions', type_='foreignkey')
    op.drop_column('game_sessions', 'ng_plus_bonuses')
    op.drop_column('game_sessions', 'selected_path')
    op.drop_column('game_sessions', 'source_session_id')
    op.drop_column('game_sessions', 'challenge_mode')
    op.drop_column('game_sessions', 'game_mode')

