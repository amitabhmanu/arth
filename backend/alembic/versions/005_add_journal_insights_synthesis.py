"""add journal insights synthesis

Revision ID: 005_journal_insights_synthesis
Revises: 004_regions_world_state_time
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '005_journal_insights_synthesis'
down_revision = '004_regions_world_state_time'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create journal_entries table
    op.create_table(
        'journal_entries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('entry_type', sa.String(50), nullable=False),  # 'auto', 'player', 'reflection', 'synthesis'
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('tags', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('category', sa.String(50), nullable=True),  # 'dialogue', 'choice', 'reflection', 'insight', 'synthesis'
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_journal_entries_session_id', 'journal_entries', ['session_id'])
    op.create_index('idx_journal_entries_entry_type', 'journal_entries', ['entry_type'])
    op.create_index('idx_journal_entries_category', 'journal_entries', ['category'])
    op.create_index('idx_journal_entries_created_at', 'journal_entries', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})
    op.create_index('idx_journal_entries_tags', 'journal_entries', ['tags'], postgresql_using='gin')

    # Create reflection_prompts table
    op.create_table(
        'reflection_prompts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('journal_entry_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('prompt_text', sa.Text(), nullable=False),
        sa.Column('player_response', sa.Text(), nullable=True),
        sa.Column('answered', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('answered_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['journal_entry_id'], ['journal_entries.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_reflection_prompts_session_id', 'reflection_prompts', ['session_id'])
    op.create_index('idx_reflection_prompts_answered', 'reflection_prompts', ['answered'])
    op.create_index('idx_reflection_prompts_journal_entry_id', 'reflection_prompts', ['journal_entry_id'])

    # Create insights table
    op.create_table(
        'insights',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('insight_type', sa.String(50), nullable=False),  # 'pattern', 'contradiction', 'growth', 'alignment'
        sa.Column('insight_text', sa.Text(), nullable=False),
        sa.Column('supporting_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('tags', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('confidence_score', sa.Float(), nullable=True),
        sa.Column('generated_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('viewed_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.CheckConstraint('confidence_score >= 0 AND confidence_score <= 1', name='ck_insights_confidence_score'),
    )
    op.create_index('idx_insights_session_id', 'insights', ['session_id'])
    op.create_index('idx_insights_insight_type', 'insights', ['insight_type'])
    op.create_index('idx_insights_generated_at', 'insights', ['generated_at'], postgresql_using='btree', postgresql_ops={'generated_at': 'DESC'})
    op.create_index('idx_insights_viewed_at', 'insights', ['viewed_at'])
    op.create_index('idx_insights_tags', 'insights', ['tags'], postgresql_using='gin')

    # Create pattern_analyses table
    op.create_table(
        'pattern_analyses',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pattern_type', sa.String(50), nullable=False),  # 'choice', 'philosophical', 'relationship', 'temporal'
        sa.Column('pattern_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('visualization_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('analyzed_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('session_id', 'pattern_type', name='uq_pattern_analyses_session_pattern'),
    )
    op.create_index('idx_pattern_analyses_session_id', 'pattern_analyses', ['session_id'])
    op.create_index('idx_pattern_analyses_pattern_type', 'pattern_analyses', ['pattern_type'])

    # Create synthesis_crises table
    op.create_table(
        'synthesis_crises',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('crisis_id', sa.String(100), nullable=False),  # 'conflicting_duties', etc.
        sa.Column('crisis_type', sa.String(50), nullable=False),
        sa.Column('crisis_state', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('conflicting_philosophies', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('player_resolution', postgresql.JSONB, nullable=True),
        sa.Column('triggered_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_synthesis_crises_session_id', 'synthesis_crises', ['session_id'])
    op.create_index('idx_synthesis_crises_crisis_id', 'synthesis_crises', ['crisis_id'])
    op.create_index('idx_synthesis_crises_resolved_at', 'synthesis_crises', ['resolved_at'])


def downgrade() -> None:
    op.drop_index('idx_synthesis_crises_resolved_at', table_name='synthesis_crises')
    op.drop_index('idx_synthesis_crises_crisis_id', table_name='synthesis_crises')
    op.drop_index('idx_synthesis_crises_session_id', table_name='synthesis_crises')
    op.drop_table('synthesis_crises')
    
    op.drop_index('idx_pattern_analyses_pattern_type', table_name='pattern_analyses')
    op.drop_index('idx_pattern_analyses_session_id', table_name='pattern_analyses')
    op.drop_table('pattern_analyses')
    
    op.drop_index('idx_insights_tags', table_name='insights')
    op.drop_index('idx_insights_viewed_at', table_name='insights')
    op.drop_index('idx_insights_generated_at', table_name='insights')
    op.drop_index('idx_insights_insight_type', table_name='insights')
    op.drop_index('idx_insights_session_id', table_name='insights')
    op.drop_table('insights')
    
    op.drop_index('idx_reflection_prompts_journal_entry_id', table_name='reflection_prompts')
    op.drop_index('idx_reflection_prompts_answered', table_name='reflection_prompts')
    op.drop_index('idx_reflection_prompts_session_id', table_name='reflection_prompts')
    op.drop_table('reflection_prompts')
    
    op.drop_index('idx_journal_entries_tags', table_name='journal_entries')
    op.drop_index('idx_journal_entries_created_at', table_name='journal_entries')
    op.drop_index('idx_journal_entries_category', table_name='journal_entries')
    op.drop_index('idx_journal_entries_entry_type', table_name='journal_entries')
    op.drop_index('idx_journal_entries_session_id', table_name='journal_entries')
    op.drop_table('journal_entries')

