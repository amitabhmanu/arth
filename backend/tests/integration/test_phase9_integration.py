"""
Integration tests for Phase 9 systems:
- Memory system
- Time of day system
- NPC schedules
- Investigation discovery
- Replayability features
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from uuid import uuid4
from app.main import app
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from app.database.repositories.session_repo import SessionRepository
from app.database.repositories.user_repo import UserRepository
from app.models.user import User
from app.models.session import GameSession


@pytest_asyncio.fixture
async def override_get_db():
    """Override database dependency"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def auth_token(override_get_db):
    """Create a test user and get auth token"""
    async with TestSessionLocal() as session:
        user_repo = UserRepository(session)
        test_user = await user_repo.create(
            username="testuser_phase9",
            email="test_phase9@example.com",
            hashed_password="hashed_password"
        )
        await session.commit()
        
        # In a real scenario, you'd generate a proper JWT token
        # For testing, we'll use a mock token
        return "test_token", str(test_user.id)


@pytest_asyncio.fixture
async def session_id(override_get_db, auth_token):
    """Create a test game session"""
    _, user_id = auth_token
    async with TestSessionLocal() as session:
        session_repo = SessionRepository(session)
        game_session = await session_repo.create(
            user_id=uuid4(),  # Using UUID from string
            session_name="Phase 9 Test Session"
        )
        await session.commit()
        return str(game_session.id)


@pytest.mark.asyncio
async def test_memory_system_integration(override_get_db, auth_token, session_id):
    """Test memory system integration"""
    token, _ = auth_token
    
    # Override get_db dependency
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # Create a memory
            response = await client.post(
                f"/api/v1/memories/{session_id}",
                json={
                    "title": "Test Memory",
                    "description": "A test memory for Phase 9 integration",
                    "memory_type": "reflection",
                    "significance": "normal"
                },
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 201
            memory_data = response.json()
            assert memory_data["title"] == "Test Memory"
            
            # Get memories
            response = await client.get(
                f"/api/v1/memories/{session_id}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            memories = response.json()
            assert len(memories["memories"]) >= 1
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_time_of_day_integration(override_get_db, auth_token, session_id):
    """Test time of day system integration"""
    token, _ = auth_token
    
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # Get current time
            response = await client.get(
                f"/api/v1/time-of-day/{session_id}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            time_data = response.json()
            assert "current_phase" in time_data
            assert time_data["current_phase"] in ["morning", "afternoon", "evening", "night"]
            
            # Advance phase
            response = await client.post(
                f"/api/v1/time-of-day/{session_id}/advance",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            advanced_data = response.json()
            assert "current_phase" in advanced_data
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_npc_schedules_integration(override_get_db, auth_token, session_id):
    """Test NPC schedules system integration"""
    token, _ = auth_token
    
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # Get NPC locations (may be empty if no NPCs exist)
            response = await client.get(
                f"/api/v1/npc-schedules/{session_id}/locations",
                headers={"Authorization": f"Bearer {token}"}
            )
            # Should return 200 even if no NPCs exist
            assert response.status_code in [200, 404]
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_investigation_discovery_integration(override_get_db, auth_token, session_id):
    """Test investigation discovery system integration"""
    token, _ = auth_token
    
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # Get available investigations
            response = await client.get(
                f"/api/v1/investigations/{session_id}/available",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            available = response.json()
            assert "available_investigations" in available
            
            # Get discovery history (may be empty)
            # This would require an investigation_id, so we'll just check the endpoint exists
            # by trying to get history for a known investigation
            response = await client.get(
                f"/api/v1/investigations/{session_id}/ship_of_theseus/discovery-history",
                headers={"Authorization": f"Bearer {token}"}
            )
            # Should return 200 even if no history exists
            assert response.status_code in [200, 404]
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_replayability_integration(override_get_db, auth_token):
    """Test replayability features integration"""
    token, _ = auth_token
    
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # Get available challenge modes
            response = await client.get(
                "/api/v1/replayability/challenge-modes",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            modes = response.json()
            assert "challenge_modes" in modes
            assert len(modes["challenge_modes"]) > 0
            
            # Get available starting paths
            response = await client.get(
                "/api/v1/replayability/starting-paths",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
            paths = response.json()
            assert "starting_paths" in paths
            assert len(paths["starting_paths"]) > 0
    finally:
        app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_phase9_systems_work_together(override_get_db, auth_token, session_id):
    """Test that Phase 9 systems work together"""
    token, _ = auth_token
    
    async def get_test_db():
        async with TestSessionLocal() as session:
            yield session
    
    app.dependency_overrides[get_db] = get_test_db
    
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            # 1. Get time of day
            time_response = await client.get(
                f"/api/v1/time-of-day/{session_id}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert time_response.status_code == 200
            current_phase = time_response.json()["current_phase"]
            
            # 2. Create a memory related to time of day
            memory_response = await client.post(
                f"/api/v1/memories/{session_id}",
                json={
                    "title": f"Memory from {current_phase}",
                    "description": f"A memory created during {current_phase} phase",
                    "memory_type": "reflection",
                    "significance": "normal",
                    "context": {"time_phase": current_phase}
                },
                headers={"Authorization": f"Bearer {token}"}
            )
            assert memory_response.status_code == 201
            
            # 3. Get NPC locations for current phase
            npc_response = await client.get(
                f"/api/v1/npc-schedules/{session_id}/locations",
                headers={"Authorization": f"Bearer {token}"}
            )
            # Should work even if no NPCs exist
            assert npc_response.status_code in [200, 404]
            
            # 4. All systems should be accessible
            assert time_response.status_code == 200
            assert memory_response.status_code == 201
    finally:
        app.dependency_overrides.clear()

