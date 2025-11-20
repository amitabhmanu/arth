"""add creation collaboration and evolution

Revision ID: 010_creation_collaboration_evolution
Revises: 009_achievements_progression
Create Date: 2025-01-21 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '010_creation_collaboration_evolution'
down_revision = '009_achievements_progression'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add collaboration fields to creations table
    op.add_column('creations', sa.Column('collaborators', postgresql.JSONB, nullable=False, server_default='[]'))
    op.add_column('creations', sa.Column('contributions', postgresql.JSONB, nullable=False, server_default='{}'))
    
    # Add evolution tracking fields
    op.add_column('creations', sa.Column('version', sa.String(20), nullable=False, server_default='1.0'))
    op.add_column('creations', sa.Column('evolution_history', postgresql.JSONB, nullable=False, server_default='[]'))
    op.add_column('creations', sa.Column('evolution_data', postgresql.JSONB, nullable=False, server_default='{}'))
    
    # Add index for version lookups
    op.create_index('idx_creations_version', 'creations', ['version'])


def downgrade() -> None:
    op.drop_index('idx_creations_version', table_name='creations')
    op.drop_column('creations', 'evolution_data')
    op.drop_column('creations', 'evolution_history')
    op.drop_column('creations', 'version')
    op.drop_column('creations', 'contributions')
    op.drop_column('creations', 'collaborators')

