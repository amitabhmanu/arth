"""add npcs lens

Revision ID: 007_npcs_lens
Revises: 006_legacy_creation
Create Date: 2025-01-20 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '007_npcs_lens'
down_revision = '006_legacy_creation'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create npcs table
    op.create_table(
        'npcs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('npc_id', sa.String(100), nullable=False),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('npc_type', sa.String(50), nullable=False),
        sa.Column('region_id', sa.String(50), nullable=True),
        sa.Column('location_id', sa.String(50), nullable=True),
        sa.Column('personality', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('state', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_npcs_session_id', 'npcs', ['session_id'])
    op.create_index('idx_npcs_npc_id', 'npcs', ['npc_id'])
    op.create_index('idx_npcs_region_id', 'npcs', ['region_id'])
    op.create_index('idx_npcs_npc_type', 'npcs', ['npc_type'])

    # Create npc_relationships table
    op.create_table(
        'npc_relationships',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('npc_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('other_npc_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('relationship_type', sa.String(50), nullable=False),
        sa.Column('relationship_level', sa.String(20), nullable=False, server_default='neutral'),
        sa.Column('relationship_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['npc_id'], ['npcs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['other_npc_id'], ['npcs.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_npc_relationships_session_id', 'npc_relationships', ['session_id'])
    op.create_index('idx_npc_relationships_npc_id', 'npc_relationships', ['npc_id'])
    op.create_index('idx_npc_relationships_other_npc_id', 'npc_relationships', ['other_npc_id'])

    # Create npc_interactions table
    op.create_table(
        'npc_interactions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('npc_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('interaction_type', sa.String(50), nullable=False),
        sa.Column('interaction_data', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('participants', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('outcome', postgresql.JSONB, nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['npc_id'], ['npcs.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_npc_interactions_session_id', 'npc_interactions', ['session_id'])
    op.create_index('idx_npc_interactions_npc_id', 'npc_interactions', ['npc_id'])
    op.create_index('idx_npc_interactions_interaction_type', 'npc_interactions', ['interaction_type'])
    op.create_index('idx_npc_interactions_created_at', 'npc_interactions', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})


def downgrade() -> None:
    op.drop_index('idx_npc_interactions_created_at', table_name='npc_interactions')
    op.drop_index('idx_npc_interactions_interaction_type', table_name='npc_interactions')
    op.drop_index('idx_npc_interactions_npc_id', table_name='npc_interactions')
    op.drop_index('idx_npc_interactions_session_id', table_name='npc_interactions')
    op.drop_table('npc_interactions')
    
    op.drop_index('idx_npc_relationships_other_npc_id', table_name='npc_relationships')
    op.drop_index('idx_npc_relationships_npc_id', table_name='npc_relationships')
    op.drop_index('idx_npc_relationships_session_id', table_name='npc_relationships')
    op.drop_table('npc_relationships')
    
    op.drop_index('idx_npcs_npc_type', table_name='npcs')
    op.drop_index('idx_npcs_region_id', table_name='npcs')
    op.drop_index('idx_npcs_npc_id', table_name='npcs')
    op.drop_index('idx_npcs_session_id', table_name='npcs')
    op.drop_table('npcs')

