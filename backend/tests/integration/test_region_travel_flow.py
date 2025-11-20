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
class TestRegionTravelFlow:
    """Integration tests for region travel flow"""
    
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
    
    async def test_region_travel_flow(self, auth_token, session_id):
        """Test complete region travel flow"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # 1. Get initial time status
            time_response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            assert time_response.status_code == 200
            initial_points = time_response.json()["remaining_points"]
            
            # 2. Travel to first region
            travel_response = await client.post(
                f"/api/v1/regions/{session_id}/travel",
                json={"region_id": "mountain_monasteries"},
                headers=headers
            )
            assert travel_response.status_code == 200
            assert travel_response.json()["new_region_id"] == "mountain_monasteries"
            
            # 3. Verify time was deducted
            time_response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            assert time_response.json()["remaining_points"] == initial_points - 1
            
            # 4. Get current region
            current_response = await client.get(
                f"/api/v1/regions/{session_id}/current",
                headers=headers
            )
            assert current_response.status_code == 200
            assert current_response.json()["region_id"] == "mountain_monasteries"
            
            # 5. Get region state
            state_response = await client.get(
                f"/api/v1/region-state/{session_id}/mountain_monasteries",
                headers=headers
            )
            # May not exist yet, but should not error
            assert state_response.status_code in [200, 404]

