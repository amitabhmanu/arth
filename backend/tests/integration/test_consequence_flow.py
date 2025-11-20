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
class TestConsequenceFlow:
    """Integration tests for consequence flow"""
    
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
    
    async def test_consequence_applies_to_world_state(self, auth_token, session_id):
        """Test that consequences apply to world state"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First, travel to a region
            await client.post(
                f"/api/v1/regions/{session_id}/travel",
                json={"region_id": "mountain_monasteries"},
                headers=headers
            )
            
            # Update world state with immediate consequence
            consequences = [{
                "id": "cons_1",
                "type": "immediate",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": "mountain_monasteries",
                    "changes": {"help_given": True, "help_count": 1}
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
            
            # Verify consequence was applied
            assert "mountain_monasteries" in data["global_state"]
            assert data["global_state"]["mountain_monasteries"].get("help_given") is True
    
    async def test_consequence_queue_processing(self, auth_token, session_id):
        """Test that delayed consequences are queued and processed"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Add a delayed consequence
            from datetime import datetime, timedelta
            scheduled_time = (datetime.utcnow() + timedelta(days=1)).isoformat() + "Z"
            
            consequences = [{
                "id": "cons_2",
                "type": "short_term",
                "trigger": "player_choice",
                "effects": [{
                    "region_id": "mountain_monasteries",
                    "changes": {"promise_made": True}
                }],
                "scheduled_for": scheduled_time
            }]
            
            # Update world state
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
            
            # Verify consequence is in queue
            assert len(data["consequence_queue"]) > 0
            
            # Process queue (should not process future consequences)
            process_response = await client.post(
                f"/api/v1/world-state/{session_id}/process-queue",
                headers=headers
            )
            
            assert process_response.status_code == 200
            # Queue should still have the future consequence
            assert len(process_response.json()["consequence_queue"]) > 0

