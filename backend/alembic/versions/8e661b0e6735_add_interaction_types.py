"""add_interaction_types

Revision ID: 8e661b0e6735
Revises: 008_philosophical_investigations
Create Date: 2025-11-18 21:48:31.137488

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8e661b0e6735'
down_revision: Union[str, Sequence[str], None] = '008_philosophical_investigations'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add interaction_type field to dialogue_logs table."""
    op.add_column('dialogue_logs', sa.Column('interaction_type', sa.String(50), nullable=True))


def downgrade() -> None:
    """Remove interaction_type field from dialogue_logs table."""
    op.drop_column('dialogue_logs', 'interaction_type')
