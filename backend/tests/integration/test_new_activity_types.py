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
class TestNewActivityTypes:
    """Integration tests for new activity types (study, meditation, observation)"""
    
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
    
    async def test_study_activity(self, auth_token, session_id):
        """Test allocating study activity (cost: 2 points)"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            response = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={
                    "activity_type": "study",
                    "cost": 2,
                    "location_id": "library"
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["used_attention_points"] == 2
            assert len(data["activities"]) == 1
            assert data["activities"][0]["type"] == "study"
            assert data["activities"][0]["cost"] == 2
    
    async def test_meditation_activity(self, auth_token, session_id):
        """Test allocating meditation activity (cost: 1 point)"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            response = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={
                    "activity_type": "meditation",
                    "cost": 1,
                    "mentor_id": "kenji",
                    "location_id": "meditation_hall"
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["used_attention_points"] == 1
            assert len(data["activities"]) == 1
            assert data["activities"][0]["type"] == "meditation"
            assert data["activities"][0]["cost"] == 1
    
    async def test_observation_activity(self, auth_token, session_id):
        """Test allocating observation activity (cost: 0 points - free)"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Get initial status
            initial_response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            initial_used = initial_response.json()["used_attention_points"]
            
            # Allocate observation (free)
            response = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={
                    "activity_type": "observation",
                    "cost": 0,
                    "location_id": "temple_garden"
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["used_attention_points"] == initial_used  # No cost
            assert len(data["activities"]) == 1
            assert data["activities"][0]["type"] == "observation"
            assert data["activities"][0]["cost"] == 0
    
    async def test_multiple_new_activities(self, auth_token, session_id):
        """Test allocating multiple new activity types"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Allocate study (2 points)
            response1 = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={"activity_type": "study", "cost": 2},
                headers=headers
            )
            assert response1.status_code == 200
            
            # Allocate meditation (1 point)
            response2 = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={"activity_type": "meditation", "cost": 1},
                headers=headers
            )
            assert response2.status_code == 200
            
            # Allocate observation (0 points)
            response3 = await client.post(
                f"/api/v1/time/{session_id}/allocate",
                json={"activity_type": "observation", "cost": 0},
                headers=headers
            )
            assert response3.status_code == 200
            
            # Check final status
            final_response = await client.get(
                f"/api/v1/time/{session_id}/status",
                headers=headers
            )
            final_data = final_response.json()
            
            # Should have used 3 points total (2 + 1 + 0)
            assert final_data["used_attention_points"] == 3
            assert len(final_data["activities"]) == 3
            
            activity_types = [act["type"] for act in final_data["activities"]]
            assert "study" in activity_types
            assert "meditation" in activity_types
            assert "observation" in activity_types

