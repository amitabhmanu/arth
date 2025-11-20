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
class TestTimeEndpoints:
    """Integration tests for time management endpoints"""
    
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
    
    async def test_get_time_status(self, auth_token, session_id):
        """Test getting time allocation status"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "total_attention_points" in data
            assert "used_attention_points" in data
            assert "remaining_points" in data
            assert data["total_attention_points"] == 7  # Updated from 5
    
    async def test_allocate_activity(self, auth_token, session_id):
        """Test allocating an activity"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            response = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={
                    "activity_type": "dialogue",
                    "cost": 1,
                    "region_id": "mountain_monasteries",
                    "mentor_id": "kenji"
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["used_attention_points"] == 1
            assert data["remaining_points"] == 6  # 7 - 1
            assert len(data["activities"]) == 1
    
    async def test_allocate_activity_insufficient_points(self, auth_token, session_id):
        """Test allocating activity with insufficient points"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Use all points
            for _ in range(7):  # Updated from 5
                await client.post(
                    f"/api/v1/time/{session_id}/allocate",
                    json={"activity_type": "dialogue", "cost": 1},
                    headers=headers
                )
            
            # Try to allocate one more
            response = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={"activity_type": "dialogue", "cost": 1},
                headers=headers
            )
            
            assert response.status_code == 400
            assert "Insufficient" in response.json()["detail"]

