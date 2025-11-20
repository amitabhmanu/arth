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
class TestWorldStateEndpoints:
    """Integration tests for world state endpoints"""
    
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
    
    async def test_get_world_state(self, auth_token, session_id):
        """Test getting world state"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/world-state/{session_id}",
                headers=headers
            )
            
            # May not exist yet, but should not error
            assert response.status_code in [200, 404]
    
    async def test_update_world_state(self, auth_token, session_id):
        """Test updating world state with consequences"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First ensure world state exists
            await client.get(f"/api/v1/world-state/{session_id}", headers=headers)
            
            consequences = [{
                "id": "cons_1",
                "type": "immediate",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": "mountain_monasteries",
                    "changes": {"help_given": True}
                }]
            }]
            
            response = await client.post(
                f"/api/v1/world-state/{session_id}/update",
                json={
                    "trigger": "player_choice",
                    "consequences": consequences
                },
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "global_state" in data
            assert "consequence_queue" in data
    
    async def test_process_consequence_queue(self, auth_token, session_id):
        """Test processing consequence queue"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First ensure world state exists
            await client.get(f"/api/v1/world-state/{session_id}", headers=headers)
            
            response = await client.post(
                f"/api/v1/world-state/{session_id}/process-queue",
                headers=headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "global_state" in data
            assert "consequence_queue" in data

