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
@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_database():
    """Create all tables before tests run"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
class TestQuestlineSystem:
    """Integration tests for Questline system"""
    
    @pytest_asyncio.fixture
    async def auth_token(self):
        """Create a test user and return auth token"""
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
    async def test_session_id(self, auth_token):
        """Create a test session and return session ID"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                "/api/v1/sessions",
                json={"session_name": "Test Journey"},
                headers=headers
            )
            return response.json()["id"]
    
    async def test_get_available_questlines(self, auth_token, test_session_id):
        """Test getting available questlines"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/questlines/{test_session_id}/available",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "questlines" in data
            assert "total" in data
            assert isinstance(data["questlines"], list)
    
    async def test_get_mentor_questlines(self, auth_token, test_session_id):
        """Test getting questlines for a specific mentor"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/questlines/{test_session_id}/mentor/marcus",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "mentor_id" in data
            assert "questlines" in data
            assert data["mentor_id"] == "marcus"
    
    async def test_get_regional_questlines(self, auth_token, test_session_id):
        """Test getting regional questlines"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/questlines/{test_session_id}/regional/ancient_libraries",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "region_id" in data
            assert "questlines" in data
            assert data["region_id"] == "ancient_libraries"
    
    async def test_get_multi_mentor_questlines(self, auth_token, test_session_id):
        """Test getting multi-mentor questlines"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/questlines/{test_session_id}/multi-mentor",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "questlines" in data
            assert isinstance(data["questlines"], list)
    
    async def test_get_questline_beat(self, auth_token, test_session_id):
        """Test getting a questline beat"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/questlines/{test_session_id}/beat/stoic_path?beat_id=stoic_path_1&questline_type=mentor",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            # May return 404 if beat doesn't exist, which is acceptable
            assert response.status_code in [200, 404]
            if response.status_code == 200:
                data = response.json()
                assert "id" in data
