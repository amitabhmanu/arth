"""add oauth fields to users

Revision ID: 002_oauth
Revises: 001_initial
Create Date: 2025-11-10 22:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '002_oauth'
down_revision = '001_initial'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Make password_hash nullable
    op.alter_column('users', 'password_hash',
                    existing_type=sa.String(255),
                    nullable=True)
    
    # Add OAuth fields
    op.add_column('users', sa.Column('oauth_provider', sa.String(50), nullable=True))
    op.add_column('users', sa.Column('oauth_id', sa.String(255), nullable=True))
    op.add_column('users', sa.Column('oauth_email', sa.String(255), nullable=True))
    
    # Add index on oauth_provider and oauth_id for lookups
    op.create_index('idx_users_oauth', 'users', ['oauth_provider', 'oauth_id'], unique=False)


def downgrade() -> None:
    # Drop index
    op.drop_index('idx_users_oauth', table_name='users')
    
    # Drop OAuth columns
    op.drop_column('users', 'oauth_email')
    op.drop_column('users', 'oauth_id')
    op.drop_column('users', 'oauth_provider')
    
    # Make password_hash not nullable again
    op.alter_column('users', 'password_hash',
                    existing_type=sa.String(255),
                    nullable=False)

