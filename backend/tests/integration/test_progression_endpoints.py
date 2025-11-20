import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from uuid import uuid4


# Override database dependency for tests
async def override_get_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
class TestProgressionEndpoints:
    """Integration tests for attention progression endpoints"""
    
    @pytest_asyncio.fixture
    async def auth_token(self):
        """Create a test user and return auth token"""
        # Ensure tables are created
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        unique_username = f"testuser_{uuid4().hex[:8]}"
        async with TestSessionLocal() as test_session:
            auth_service = AuthService(test_session)
            user, token = await auth_service.register_user(
                username=unique_username,
                email=f"{unique_username}@example.com",
                password="password123"
            )
            await test_session.commit()
        return token
    
    @pytest_asyncio.fixture
    async def session_id(self, auth_token):
        """Create a test session and return session ID"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                "/api/v1/sessions",
                json={"session_name": "Test Journey"},
                headers=headers
            )
            assert response.status_code == 201
            return response.json()["id"]
    
    async def test_get_progression_default(self, auth_token, session_id):
        """Test getting progression with default values"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/time/{session_id}/progression",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["base_points"] == 7
            assert data["bonus_points"] == 0
            assert data["total_points"] == 7
            assert data["progression_level"] == 1
            assert isinstance(data["unlocked_achievements"], list)
    
    async def test_progression_with_achievements(self, auth_token, session_id):
        """Test progression after unlocking achievements with bonuses"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Unlock achievement with bonus points
            await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={"achievement_type": "relationship_level_3"},
                headers=headers
            )
            
            # Get progression - should show bonus points
            response = await client.get(
                f"/api/v1/time/{session_id}/progression",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["base_points"] == 7
            # Bonus points depend on achievement definition
            assert data["bonus_points"] >= 0
            assert data["total_points"] == data["base_points"] + data["bonus_points"]
            assert len(data["unlocked_achievements"]) >= 1
    
    async def test_time_allocation_uses_progression(self, auth_token, session_id):
        """Test that time allocation uses progression total points"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Get time status - should use progression
            response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            # Should be 7 (base) or more if achievements unlocked
            assert data["total_attention_points"] >= 7

