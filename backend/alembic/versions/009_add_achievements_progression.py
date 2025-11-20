"""add achievements and attention progression

Revision ID: 009_achievements_progression
Revises: 008_philosophical_investigations
Create Date: 2025-01-21 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '009_achievements_progression'
down_revision = '008_philosophical_investigations'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create achievements table
    op.create_table(
        'achievements',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('achievement_type', sa.String(100), nullable=False),
        sa.Column('unlocked_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_achievements_session_id', 'achievements', ['session_id'])
    op.create_index('idx_achievements_achievement_type', 'achievements', ['achievement_type'])
    op.create_index('idx_achievements_unlocked_at', 'achievements', ['unlocked_at'])

    # Create attention_progressions table
    op.create_table(
        'attention_progressions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column('base_points', sa.Integer(), nullable=False, server_default='7'),
        sa.Column('bonus_points', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('total_points', sa.Integer(), nullable=False, server_default='7'),
        sa.Column('progression_level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('unlocked_achievements', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.CheckConstraint('base_points > 0', name='ck_attention_progressions_base_points'),
        sa.CheckConstraint('bonus_points >= 0', name='ck_attention_progressions_bonus_points'),
        sa.CheckConstraint('total_points > 0', name='ck_attention_progressions_total_points'),
        sa.CheckConstraint('progression_level >= 1', name='ck_attention_progressions_progression_level'),
    )
    op.create_index('idx_attention_progressions_session_id', 'attention_progressions', ['session_id'])

    # Update time_allocations default to 7
    op.alter_column('time_allocations', 'total_attention_points',
                    server_default='7',
                    existing_type=sa.Integer(),
                    existing_nullable=False)


def downgrade() -> None:
    # Revert time_allocations default to 5
    op.alter_column('time_allocations', 'total_attention_points',
                    server_default='5',
                    existing_type=sa.Integer(),
                    existing_nullable=False)
    
    op.drop_index('idx_attention_progressions_session_id', table_name='attention_progressions')
    op.drop_table('attention_progressions')
    
    op.drop_index('idx_achievements_unlocked_at', table_name='achievements')
    op.drop_index('idx_achievements_achievement_type', table_name='achievements')
    op.drop_index('idx_achievements_session_id', table_name='achievements')
    op.drop_table('achievements')

