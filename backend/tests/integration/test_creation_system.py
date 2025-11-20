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
class TestCreationSystem:
    """Integration tests for Creation system"""
    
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
    
    async def test_create_creation(self, auth_token, test_session_id):
        """Test creating a creation"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                f"/api/v1/creations/{test_session_id}",
                json={
                    "creation_type": "art",
                    "title": "Test Art",
                    "description": "A test artwork",
                    "content": {"medium": "painting", "style": "abstract"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["creation_type"] == "art"
            assert data["released"] == "draft"
    
    async def test_get_creations(self, auth_token, test_session_id):
        """Test getting creations for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/creations/{test_session_id}",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "creations" in data
            assert isinstance(data["creations"], list)
    
    async def test_release_creation(self, auth_token, test_session_id):
        """Test releasing a creation"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First create a creation
            create_response = await client.post(
                f"/api/v1/creations/{test_session_id}",
                json={
                    "creation_type": "writing",
                    "title": "Test Writing",
                    "description": "A test piece of writing",
                    "content": {"genre": "philosophy"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            creation_id = create_response.json()["id"]
            
            # Then release it
            response = await client.post(
                f"/api/v1/creations/{test_session_id}/{creation_id}/release",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["released"] == "released"
            assert "released_at" in data
    
    async def test_get_creation_impact(self, auth_token, test_session_id):
        """Test getting creation impact"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First create and release a creation
            create_response = await client.post(
                f"/api/v1/creations/{test_session_id}",
                json={
                    "creation_type": "teaching",
                    "title": "Test Teaching",
                    "description": "A test teaching",
                    "content": {"format": "lecture"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            creation_id = create_response.json()["id"]
            
            # Release it
            await client.post(
                f"/api/v1/creations/{test_session_id}/{creation_id}/release",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            # Get impact
            response = await client.get(
                f"/api/v1/creations/{test_session_id}/{creation_id}/impact",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "impact_score" in data
            assert "impacts_count" in data
