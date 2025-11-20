"""add legacy creation

Revision ID: 006_legacy_creation
Revises: 005_journal_insights_synthesis
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '006_legacy_creation'
down_revision = '005_journal_insights_synthesis'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create creations table
    op.create_table(
        'creations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('creation_type', sa.String(50), nullable=False),  # 'art', 'writing', 'structure', 'teaching', 'garden', 'music'
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('content', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('impact_score', sa.Float(), nullable=True, server_default='0.0'),
        sa.Column('released', sa.String(10), nullable=False, server_default='draft'),  # 'draft', 'released', 'abandoned'
        sa.Column('released_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_creations_session_id', 'creations', ['session_id'])
    op.create_index('idx_creations_creation_type', 'creations', ['creation_type'])
    op.create_index('idx_creations_released', 'creations', ['released'])
    op.create_index('idx_creations_created_at', 'creations', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})

    # Create creation_impacts table
    op.create_table(
        'creation_impacts',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('creation_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('npc_id', sa.String(100), nullable=True),
        sa.Column('region_id', sa.String(50), nullable=True),
        sa.Column('impact_type', sa.String(50), nullable=False),  # 'viewed', 'interpreted', 'modified', 'inspired', 'rejected'
        sa.Column('impact_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['creation_id'], ['creations.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_creation_impacts_creation_id', 'creation_impacts', ['creation_id'])
    op.create_index('idx_creation_impacts_npc_id', 'creation_impacts', ['npc_id'])
    op.create_index('idx_creation_impacts_region_id', 'creation_impacts', ['region_id'])
    op.create_index('idx_creation_impacts_impact_type', 'creation_impacts', ['impact_type'])
    op.create_index('idx_creation_impacts_created_at', 'creation_impacts', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})

    # Create legacy table
    op.create_table(
        'legacy',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('legacy_type', sa.String(50), nullable=False),  # 'creation', 'teaching', 'relationship', 'community_structure'
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('source_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('source_type', sa.String(50), nullable=True),  # 'creation', 'relationship', 'choice', etc.
        sa.Column('persistence_score', sa.Float(), nullable=False, server_default='0.0'),  # 0.0 to 1.0
        sa.Column('mutation_history', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('impact_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('last_updated', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_legacy_session_id', 'legacy', ['session_id'])
    op.create_index('idx_legacy_legacy_type', 'legacy', ['legacy_type'])
    op.create_index('idx_legacy_persistence_score', 'legacy', ['persistence_score'], postgresql_using='btree', postgresql_ops={'persistence_score': 'DESC'})
    op.create_index('idx_legacy_created_at', 'legacy', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})
    op.create_index('idx_legacy_last_updated', 'legacy', ['last_updated'], postgresql_using='btree', postgresql_ops={'last_updated': 'DESC'})


def downgrade() -> None:
    op.drop_index('idx_legacy_last_updated', table_name='legacy')
    op.drop_index('idx_legacy_created_at', table_name='legacy')
    op.drop_index('idx_legacy_persistence_score', table_name='legacy')
    op.drop_index('idx_legacy_legacy_type', table_name='legacy')
    op.drop_index('idx_legacy_session_id', table_name='legacy')
    op.drop_table('legacy')
    
    op.drop_index('idx_creation_impacts_created_at', table_name='creation_impacts')
    op.drop_index('idx_creation_impacts_impact_type', table_name='creation_impacts')
    op.drop_index('idx_creation_impacts_region_id', table_name='creation_impacts')
    op.drop_index('idx_creation_impacts_npc_id', table_name='creation_impacts')
    op.drop_index('idx_creation_impacts_creation_id', table_name='creation_impacts')
    op.drop_table('creation_impacts')
    
    op.drop_index('idx_creations_created_at', table_name='creations')
    op.drop_index('idx_creations_released', table_name='creations')
    op.drop_index('idx_creations_creation_type', table_name='creations')
    op.drop_index('idx_creations_session_id', table_name='creations')
    op.drop_table('creations')

