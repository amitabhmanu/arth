"""add regions world state time

Revision ID: 004_regions_world_state_time
Revises: 003_relationships_profile
Create Date: 2025-01-20 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004_regions_world_state_time'
down_revision = '003_relationships_profile'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add current_region_id to game_sessions table
    op.add_column('game_sessions', sa.Column('current_region_id', sa.String(50), nullable=True))
    op.create_index('idx_game_sessions_current_region_id', 'game_sessions', ['current_region_id'])

    # Create world_states table
    op.create_table(
        'world_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('global_state', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('consequence_queue', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('session_id', name='uq_world_states_session_id'),
    )
    op.create_index('idx_world_states_session_id', 'world_states', ['session_id'])

    # Create region_states table
    op.create_table(
        'region_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('region_id', sa.String(50), nullable=False),
        sa.Column('region_state', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('visual_changes', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('session_id', 'region_id', name='uq_region_states_session_region'),
    )
    op.create_index('idx_region_states_session_id', 'region_states', ['session_id'])
    op.create_index('idx_region_states_region_id', 'region_states', ['region_id'])

    # Create location_states table
    op.create_table(
        'location_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('region_state_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('location_id', sa.String(100), nullable=False),
        sa.Column('location_state', postgresql.JSONB, nullable=False, server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['region_state_id'], ['region_states.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('region_state_id', 'location_id', name='uq_location_states_region_location'),
    )
    op.create_index('idx_location_states_region_state_id', 'location_states', ['region_state_id'])

    # Create time_allocations table
    op.create_table(
        'time_allocations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('allocation_date', sa.Date(), nullable=False),
        sa.Column('total_attention_points', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('used_attention_points', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('activities', postgresql.JSONB, nullable=False, server_default='[]'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), onupdate=sa.func.now()),
        sa.ForeignKeyConstraint(['session_id'], ['game_sessions.id'], ondelete='CASCADE'),
        sa.CheckConstraint('total_attention_points > 0', name='ck_time_allocations_total_points'),
        sa.CheckConstraint('used_attention_points >= 0', name='ck_time_allocations_used_points'),
        sa.UniqueConstraint('session_id', 'allocation_date', name='uq_time_allocations_session_date'),
    )
    op.create_index('idx_time_allocations_session_id', 'time_allocations', ['session_id'])
    op.create_index('idx_time_allocations_date', 'time_allocations', ['allocation_date'], postgresql_using='btree', postgresql_ops={'allocation_date': 'DESC'})

    # Create state_history table
    op.create_table(
        'state_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('world_state_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('change_type', sa.String(50), nullable=False),
        sa.Column('previous_state', postgresql.JSONB, nullable=True),
        sa.Column('new_state', postgresql.JSONB, nullable=False),
        sa.Column('trigger', sa.String(200), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['world_state_id'], ['world_states.id'], ondelete='CASCADE'),
    )
    op.create_index('idx_state_history_world_state_id', 'state_history', ['world_state_id'])
    op.create_index('idx_state_history_created_at', 'state_history', ['created_at'], postgresql_using='btree', postgresql_ops={'created_at': 'DESC'})
    op.create_index('idx_state_history_change_type', 'state_history', ['change_type'])


def downgrade() -> None:
    op.drop_index('idx_state_history_change_type', table_name='state_history')
    op.drop_index('idx_state_history_created_at', table_name='state_history')
    op.drop_index('idx_state_history_world_state_id', table_name='state_history')
    op.drop_table('state_history')
    
    op.drop_index('idx_time_allocations_date', table_name='time_allocations')
    op.drop_index('idx_time_allocations_session_id', table_name='time_allocations')
    op.drop_table('time_allocations')
    
    op.drop_index('idx_location_states_region_state_id', table_name='location_states')
    op.drop_table('location_states')
    
    op.drop_index('idx_region_states_region_id', table_name='region_states')
    op.drop_index('idx_region_states_session_id', table_name='region_states')
    op.drop_table('region_states')
    
    op.drop_index('idx_world_states_session_id', table_name='world_states')
    op.drop_table('world_states')
    
    op.drop_index('idx_game_sessions_current_region_id', table_name='game_sessions')
    op.drop_column('game_sessions', 'current_region_id')

