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
class TestLensSystem:
    """Integration tests for Lens switching system"""
    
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
    
    async def test_get_available_lenses(self, auth_token):
        """Test getting available lenses"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/lens/available",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "available_lenses" in data
            assert len(data["available_lenses"]) > 0
            assert any(lens["lens"] == "stoicism" for lens in data["available_lenses"])
    
    async def test_get_active_lens(self, auth_token, test_session_id):
        """Test getting active lens for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/lens/{test_session_id}/active",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "active_lens" in data
            assert "lens_info" in data
            assert data["active_lens"] == "neutral"  # Default
    
    async def test_set_active_lens(self, auth_token, test_session_id):
        """Test setting active lens"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                f"/api/v1/lens/{test_session_id}/set",
                json={"lens": "stoicism"},
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["active_lens"] == "stoicism"
            assert "lens_info" in data
            assert data["lens_info"]["name"] == "Stoic Lens"
    
    async def test_set_invalid_lens(self, auth_token, test_session_id):
        """Test setting invalid lens returns error"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                f"/api/v1/lens/{test_session_id}/set",
                json={"lens": "invalid_lens"},
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 400
    
    async def test_get_lens_history(self, auth_token, test_session_id):
        """Test getting lens switch history"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First switch lenses a couple times
            await client.post(
                f"/api/v1/lens/{test_session_id}/set",
                json={"lens": "stoicism"},
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            await client.post(
                f"/api/v1/lens/{test_session_id}/set",
                json={"lens": "buddhism"},
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            # Get history
            response = await client.get(
                f"/api/v1/lens/{test_session_id}/history",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "history" in data
            assert "total_switches" in data
            assert data["total_switches"] >= 2
