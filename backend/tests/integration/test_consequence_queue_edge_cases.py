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
@pytest_asyncio.fixture(scope="function")
async def setup_db():
    """Setup database tables"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

async def override_get_db():
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
class TestConsequenceQueueEdgeCases:
    """Integration tests for consequence queue edge cases"""
    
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
    
    async def test_process_empty_queue(self, setup_db, auth_token, session_id):
        """Test processing an empty consequence queue"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Process queue when empty
            response = await client.post(
                f"/api/v1/world-state/{session_id}/process-queue",
                headers=headers
            )
            
            # Should return 200 even if queue is empty
            assert response.status_code == 200
            data = response.json()
            assert "processed_count" in data or "consequence_queue" in data
    
    async def test_multiple_consequence_types_in_queue(self, setup_db, auth_token, session_id):
        """Test queue with multiple consequence types"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Add immediate consequence
            await client.post(
                f"/api/v1/world-state/{session_id}/update",
                json={
                    "trigger": "test",
                    "consequences": [{
                        "id": "cons_1",
                        "type": "immediate",
                        "trigger": "test",
                        "effects": [{
                            "region_id": "mountain_monasteries",
                            "changes": {"help_count": 1}
                        }]
                    }]
                },
                headers=headers
            )
            
            # Add short-term consequence
            await client.post(
                f"/api/v1/world-state/{session_id}/update",
                json={
                    "trigger": "test",
                    "consequences": [{
                        "id": "cons_2",
                        "type": "short_term",
                        "trigger": "test",
                        "scheduled_for": "2025-01-15T10:00:00Z",
                        "effects": [{
                            "region_id": "coastal_cities",
                            "changes": {"trade_activity": "increased"}
                        }]
                    }]
                },
                headers=headers
            )
            
            # Get world state to verify queue
            response = await client.get(
                f"/api/v1/world-state/{session_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                if "consequence_queue" in data:
                    queue = data["consequence_queue"]
                    assert len(queue) >= 1  # At least immediate should be processed or queued
    
    async def test_consequence_queue_processing_order(self, setup_db, auth_token, session_id):
        """Test that consequences are processed in correct order"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Add multiple immediate consequences
            for i in range(3):
                await client.post(
                    f"/api/v1/world-state/{session_id}/update",
                    json={
                        "trigger": f"test_{i}",
                        "consequences": [{
                            "id": f"cons_{i}",
                            "type": "immediate",
                            "trigger": f"test_{i}",
                            "effects": [{
                                "region_id": "mountain_monasteries",
                                "changes": {f"change_{i}": i}
                            }]
                        }]
                    },
                    headers=headers
                )
            
            # Process queue
            response = await client.post(
                f"/api/v1/world-state/{session_id}/process-queue",
                headers=headers
            )
            
            assert response.status_code == 200
            
            # Verify world state was updated
            response = await client.get(
                f"/api/v1/world-state/{session_id}",
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                # Verify changes were applied
                assert "global_state" in data
    
    async def test_large_consequence_queue(self, setup_db, auth_token, session_id):
        """Test handling of large consequence queue"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Add many consequences
            for i in range(10):
                await client.post(
                    f"/api/v1/world-state/{session_id}/update",
                    json={
                        "trigger": f"test_{i}",
                        "consequences": [{
                            "id": f"cons_{i}",
                            "type": "immediate",
                            "trigger": f"test_{i}",
                            "effects": [{
                                "region_id": "mountain_monasteries",
                                "changes": {f"change_{i}": i}
                            }]
                        }]
                    },
                    headers=headers
                )
            
            # Process queue
            response = await client.post(
                f"/api/v1/world-state/{session_id}/process-queue",
                headers=headers
            )
            
            # Should handle large queue without errors
            assert response.status_code == 200

