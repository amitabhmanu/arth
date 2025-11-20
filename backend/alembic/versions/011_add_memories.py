"""add memories

Revision ID: 011_add_memories
Revises: 010_creation_collaboration_evolution
Create Date: 2025-01-22 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '011_add_memories'
down_revision = '010_creation_collaboration_evolution'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create memories table
    op.create_table(
        'memories',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('memory_type', sa.String(50), nullable=False),  # 'dialogue', 'location', 'event', 'reflection', 'achievement', 'creation'
        sa.Column('source_id', sa.String(200), nullable=True),
        sa.Column('source_type', sa.String(50), nullable=True),  # 'mentor', 'location', 'event', 'creation', etc.
        sa.Column('context', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('metadata', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('significance_score', sa.String(20), nullable=False, server_default='normal'),  # 'low', 'normal', 'high', 'profound'
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_memories_session_id', 'memories', ['session_id'])
    op.create_index('idx_memories_memory_type', 'memories', ['memory_type'])
    op.create_index('idx_memories_source_id', 'memories', ['source_id'])
    op.create_index('idx_memories_created_at', 'memories', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})


def downgrade() -> None:
    op.drop_index('idx_memories_created_at', table_name='memories')
    op.drop_index('idx_memories_source_id', table_name='memories')
    op.drop_index('idx_memories_memory_type', table_name='memories')
    op.drop_index('idx_memories_session_id', table_name='memories')
    op.drop_table('memories')

