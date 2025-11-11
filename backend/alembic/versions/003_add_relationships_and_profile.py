"""add relationships and profile

Revision ID: 003_relationships_profile
Revises: 002_oauth
Create Date: 2025-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_relationships_profile'
down_revision = '002_oauth'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create relationships table
    op.create_table(
        'relationships',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('mentor_id', sa.String(50), nullable=False),
        sa.Column('understanding_level', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('trust_level', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('impact_level', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('relationship_level', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('progression_history', postgresql.JSONB, nullable=True, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('session_id', 'mentor_id', name='uq_relationships_session_mentor'),
        sa.CheckConstraint('understanding_level >= 0 AND understanding_level <= 100', name='ck_relationships_understanding'),
        sa.CheckConstraint('trust_level >= 0 AND trust_level <= 100', name='ck_relationships_trust'),
        sa.CheckConstraint('impact_level >= 0 AND impact_level <= 100', name='ck_relationships_impact'),
        sa.CheckConstraint('relationship_level >= 1 AND relationship_level <= 4', name='ck_relationships_level'),
    )
    op.create_index('idx_relationships_session_id', 'relationships', ['session_id'])
    op.create_index('idx_relationships_mentor_id', 'relationships', ['mentor_id'])
    op.create_index('idx_relationships_level', 'relationships', ['session_id', 'relationship_level'])

    # Create philosophical_profiles table
    op.create_table(
        'philosophical_profiles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False, unique=True),
        sa.Column('alignment_scores', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('choice_patterns', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('dominant_traditions', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_philosophical_profiles_session_id', 'philosophical_profiles', ['session_id'])

    # Create choice_logs table
    op.create_table(
        'choice_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('choice_id', sa.String(100), nullable=False),
        sa.Column('choice_text', sa.Text(), nullable=False),
        sa.Column('choice_type', sa.String(20), nullable=False),
        sa.Column('context', sa.String(100), nullable=False),
        sa.Column('impact_data', postgresql.JSONB, nullable=True, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_choice_logs_session_id', 'choice_logs', ['session_id'])
    op.create_index('idx_choice_logs_context', 'choice_logs', ['session_id', 'context'])
    op.create_index('idx_choice_logs_created_at', 'choice_logs', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})


def downgrade() -> None:
    op.drop_index('idx_choice_logs_created_at', table_name='choice_logs')
    op.drop_index('idx_choice_logs_context', table_name='choice_logs')
    op.drop_index('idx_choice_logs_session_id', table_name='choice_logs')
    op.drop_table('choice_logs')
    
    op.drop_index('idx_philosophical_profiles_session_id', table_name='philosophical_profiles')
    op.drop_table('philosophical_profiles')
    
    op.drop_index('idx_relationships_level', table_name='relationships')
    op.drop_index('idx_relationships_mentor_id', table_name='relationships')
    op.drop_index('idx_relationships_session_id', table_name='relationships')
    op.drop_table('relationships')

