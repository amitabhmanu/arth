import pytest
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
class TestRegionEndpoints:
    """Integration tests for region endpoints"""
    
    @pytest.fixture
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
    
    @pytest.fixture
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
    
    async def test_list_regions(self, auth_token):
        """Test listing all regions"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get("/api/v1/regions", headers=headers)
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
            assert len(data) > 0
            assert all("id" in region for region in data)
            assert all("name" in region for region in data)
    
    async def test_get_region(self, auth_token):
        """Test getting a specific region"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                "/api/v1/regions/mountain_monasteries",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == "mountain_monasteries"
            assert "name" in data
            assert "locations" in data
    
    async def test_get_current_region(self, auth_token, session_id):
        """Test getting current region for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/regions/{session_id}/current",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "region_id" in data
    
    async def test_travel_to_region(self, auth_token, session_id):
        """Test traveling to a region"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First, create a time allocation
            time_response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            assert time_response.status_code == 200
            
            # Travel to region
            response = await client.post(
                f"/api/v1/regions/{session_id}/travel",
                json={"region_id": "mountain_monasteries"},
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["new_region_id"] == "mountain_monasteries"
            assert data["attention_cost"] == 1
    
    async def test_get_region_state(self, auth_token, session_id):
        """Test getting region state"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First create region state by traveling
            await client.post(
                f"/api/v1/regions/{session_id}/travel",
                json={"region_id": "mountain_monasteries"},
                headers=headers
            )
            
            response = await client.get(
                f"/api/v1/region-state/{session_id}/mountain_monasteries",
                headers=headers
            )
            
            # May not exist yet, but should not error
            assert response.status_code in [200, 404]

