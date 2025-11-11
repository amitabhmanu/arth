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
class TestRelationshipEndpoints:
    """Integration tests for relationship endpoints"""
    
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
    
    async def test_get_relationships_empty(self, auth_token, session_id):
        """Test getting relationships when none exist"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/relationships/{session_id}",
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert "relationships" in data
            assert data["relationships"] == []
    
    async def test_get_relationship_not_found(self, auth_token, session_id):
        """Test getting a specific relationship that doesn't exist"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/relationships/{session_id}/marcus",
                headers=headers
            )
            assert response.status_code == 404
    
    async def test_update_relationship_creates_new(self, auth_token, session_id):
        """Test that updating a relationship creates it if it doesn't exist"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 8,
                    "impact_delta": 12,
                    "trigger": "first_meeting"
                },
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert data["mentor_id"] == "marcus"
            assert data["understanding_level"] == 10
            assert data["trust_level"] == 8
            assert data["impact_level"] == 12
            assert data["relationship_level"] == 1
    
    async def test_update_relationship_updates_existing(self, auth_token, session_id):
        """Test updating an existing relationship"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Create relationship
            await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 8,
                    "impact_delta": 12,
                    "trigger": "first_meeting"
                },
                headers=headers
            )
            
            # Update it
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 5,
                    "trust_delta": 3,
                    "impact_delta": 4,
                    "trigger": "dialogue"
                },
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert data["understanding_level"] == 15
            assert data["trust_level"] == 11
            assert data["impact_level"] == 16
    
    async def test_get_relationship_after_update(self, auth_token, session_id):
        """Test getting a relationship after updating it"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Create relationship
            await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 8,
                    "impact_delta": 12,
                    "trigger": "first_meeting"
                },
                headers=headers
            )
            
            # Get it
            response = await client.get(
                f"/api/v1/relationships/{session_id}/marcus",
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert data["mentor_id"] == "marcus"
            assert data["understanding_level"] == 10
    
    async def test_get_all_relationships_multiple(self, auth_token, session_id):
        """Test getting all relationships for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Create multiple relationships
            await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 8,
                    "impact_delta": 12,
                    "trigger": "first_meeting"
                },
                headers=headers
            )
            await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "kenji",
                    "understanding_delta": 15,
                    "trust_delta": 10,
                    "impact_delta": 14,
                    "trigger": "first_meeting"
                },
                headers=headers
            )
            
            # Get all
            response = await client.get(
                f"/api/v1/relationships/{session_id}",
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert len(data["relationships"]) == 2
            mentor_ids = {r["mentor_id"] for r in data["relationships"]}
            assert "marcus" in mentor_ids
            assert "kenji" in mentor_ids
    
    async def test_relationship_level_progression(self, auth_token, session_id):
        """Test that relationship level progresses correctly"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Start at level 1
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 20,
                    "trust_delta": 20,
                    "impact_delta": 20,
                    "trigger": "initial"
                },
                headers=headers
            )
            assert response.json()["relationship_level"] == 1
            
            # Progress to level 2
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 10,
                    "impact_delta": 10,
                    "trigger": "dialogue"
                },
                headers=headers
            )
            assert response.json()["relationship_level"] == 2
    
    async def test_relationship_progression_history(self, auth_token, session_id):
        """Test that progression history is tracked"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Create and progress
            await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 20,
                    "trust_delta": 20,
                    "impact_delta": 20,
                    "trigger": "initial"
                },
                headers=headers
            )
            
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 10,
                    "trust_delta": 10,
                    "impact_delta": 10,
                    "trigger": "dialogue"
                },
                headers=headers
            )
            
            data = response.json()
            assert "progression_history" in data
            assert len(data["progression_history"]) == 2
            assert data["progression_history"][1]["level"] == 2
    
    async def test_update_relationship_validates_deltas(self, auth_token, session_id):
        """Test that invalid delta values are rejected"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Test delta out of range
            response = await client.post(
                f"/api/v1/relationships/{session_id}/update",
                json={
                    "mentor_id": "marcus",
                    "understanding_delta": 51,
                    "trust_delta": 0,
                    "impact_delta": 0,
                    "trigger": "test"
                },
                headers=headers
            )
            assert response.status_code == 400

