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
class TestAchievementEndpoints:
    """Integration tests for achievement endpoints"""
    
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
    
    async def test_get_achievements_empty(self, auth_token, session_id):
        """Test getting achievements when none exist"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/achievements/{session_id}",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
            assert len(data) == 0
    
    async def test_unlock_achievement(self, auth_token, session_id):
        """Test unlocking an achievement"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={
                    "achievement_type": "relationship_level_2",
                    "metadata": {"mentor_id": "marcus", "level": 2}
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["achievement_type"] == "relationship_level_2"
            assert data["metadata"]["mentor_id"] == "marcus"
            assert "id" in data
            assert "unlocked_at" in data
    
    async def test_unlock_duplicate_achievement(self, auth_token, session_id):
        """Test unlocking the same achievement twice"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Unlock first time
            response1 = await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={
                    "achievement_type": "relationship_level_3",
                    "metadata": {"mentor_id": "kenji"}
                },
                headers=headers
            )
            assert response1.status_code == 200
            
            # Try to unlock again
            response2 = await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={
                    "achievement_type": "relationship_level_3",
                    "metadata": {"mentor_id": "kenji"}
                },
                headers=headers
            )
            assert response2.status_code == 200
            # Should return existing achievement
            assert response1.json()["id"] == response2.json()["id"]
    
    async def test_check_achievements(self, auth_token, session_id):
        """Test checking for new achievements"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First check - should find none if no relationships exist
            response = await client.post(
                f"/api/v1/achievements/{session_id}/check",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
    
    async def test_get_achievements_after_unlock(self, auth_token, session_id):
        """Test getting achievements after unlocking some"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Unlock two achievements
            await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={"achievement_type": "journal_10"},
                headers=headers
            )
            await client.post(
                f"/api/v1/achievements/{session_id}/unlock",
                json={"achievement_type": "exploration_all_regions"},
                headers=headers
            )
            
            # Get all achievements
            response = await client.get(
                f"/api/v1/achievements/{session_id}",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2
            achievement_types = [ach["achievement_type"] for ach in data]
            assert "journal_10" in achievement_types
            assert "exploration_all_regions" in achievement_types

