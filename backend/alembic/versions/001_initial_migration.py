"""Initial migration

Revision ID: 001_initial
Revises: 
Create Date: 2025-11-10 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('username', sa.String(50), nullable=False, unique=True),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
    )
    op.create_index('idx_users_email', 'users', ['email'])
    op.create_index('idx_users_username', 'users', ['username'])

    # Create game_sessions table
    op.create_table(
        'game_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('session_name', sa.String(100), nullable=False, server_default='New Game'),
        sa.Column('game_state', postgresql.JSON, nullable=False, server_default='{}'),
        sa.Column('current_mentor_id', sa.String(50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.Column('last_played_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_game_sessions_user_id', 'game_sessions', ['user_id'])
    op.create_index('idx_game_sessions_last_played', 'game_sessions', ['last_played_at'])

    # Create dialogue_logs table
    op.create_table(
        'dialogue_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('mentor_id', sa.String(50), nullable=False),
        sa.Column('mentor_message', sa.Text(), nullable=False),
        sa.Column('player_input', sa.Text(), nullable=True),
        sa.Column('input_type', sa.String(20), nullable=False),
        sa.Column('choice_data', postgresql.JSON, nullable=True),
        sa.Column('llm_metadata', postgresql.JSON, nullable=True),
        sa.Column('sequence_number', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_dialogue_logs_session_id', 'dialogue_logs', ['session_id'])
    op.create_index('idx_dialogue_logs_sequence', 'dialogue_logs', ['session_id', 'sequence_number'])


def downgrade() -> None:
    op.drop_table('dialogue_logs')
    op.drop_table('game_sessions')
    op.drop_table('users')

