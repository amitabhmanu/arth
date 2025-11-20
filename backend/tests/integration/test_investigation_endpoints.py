import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from uuid import uuid4
import json
from pathlib import Path


# Override database dependency for tests
@pytest_asyncio.fixture(scope="module", autouse=True)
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
class TestInvestigationEndpoints:
    """Integration tests for investigation endpoints"""
    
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
    
    @pytest.fixture
    def auth_headers(self, auth_token):
        """Return auth headers"""
        return {"Authorization": f"Bearer {auth_token}"}
    
    @pytest_asyncio.fixture
    async def client(self):
        """Create test client"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            yield client
    
    async def test_get_available_investigations(self, client, auth_headers, session_id):
        """Test getting available investigations"""
        response = await client.get(
            f"/api/v1/investigations/{session_id}/available",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "available_investigations" in data
        assert isinstance(data["available_investigations"], list)
    
    async def test_get_available_investigations_with_region(self, client, auth_headers, session_id):
        """Test getting available investigations filtered by region"""
        response = await client.get(
            f"/api/v1/investigations/{session_id}/available?region=stoic_plains",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "available_investigations" in data
    
    async def test_get_available_investigations_with_observations(self, client, auth_headers, session_id):
        """Test getting available investigations filtered by observations"""
        response = await client.get(
            f"/api/v1/investigations/{session_id}/available?observations=ship,identity,change",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "available_investigations" in data
    
    async def test_get_discovered_investigations(self, client, auth_headers, session_id):
        """Test getting discovered investigations"""
        response = await client.get(
            f"/api/v1/investigations/{session_id}/discovered",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "discovered_investigations" in data
        assert isinstance(data["discovered_investigations"], list)
    
    async def test_get_discovered_investigations_completed(self, client, auth_headers, session_id):
        """Test getting only completed investigations"""
        response = await client.get(
            f"/api/v1/investigations/{session_id}/discovered?completed=true",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "discovered_investigations" in data
    
    async def test_discover_investigation(self, client, auth_headers, session_id):
        """Test discovering an investigation"""
        # First get available investigations
        available_response = await client.get(
            f"/api/v1/investigations/{session_id}/available",
            headers=auth_headers
        )
        assert available_response.status_code == 200
        available = available_response.json()["available_investigations"]
        
        if len(available) > 0:
            investigation_id = available[0]["investigation_id"]
            
            # Discover the investigation
            response = await client.post(
                f"/api/v1/investigations/{session_id}/discover",
                json={"investigation_id": investigation_id},
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "investigation" in data
            assert data["investigation"]["investigation_id"] == investigation_id
            assert "message" in data
    
    async def test_get_investigation(self, client, auth_headers, session_id):
        """Test getting a specific investigation"""
        # First discover an investigation
        available_response = await client.get(
            f"/api/v1/investigations/{session_id}/available",
            headers=auth_headers
        )
        available = available_response.json()["available_investigations"]
        
        if len(available) > 0:
            investigation_id = available[0]["investigation_id"]
            
            # Discover it
            await client.post(
                f"/api/v1/investigations/{session_id}/discover",
                json={"investigation_id": investigation_id},
                headers=auth_headers
            )
            
            # Get the investigation
            response = await client.get(
                f"/api/v1/investigations/{session_id}/{investigation_id}",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "investigation" in data
            assert data["investigation"]["investigation_id"] == investigation_id
    
    async def test_progress_investigation(self, client, auth_headers, session_id):
        """Test progressing an investigation"""
        # First discover an investigation
        available_response = await client.get(
            f"/api/v1/investigations/{session_id}/available",
            headers=auth_headers
        )
        available = available_response.json()["available_investigations"]
        
        if len(available) > 0:
            investigation_id = available[0]["investigation_id"]
            
            # Discover it
            discover_response = await client.post(
                f"/api/v1/investigations/{session_id}/discover",
                json={"investigation_id": investigation_id},
                headers=auth_headers
            )
            assert discover_response.status_code == 200
            
            # Progress the investigation
            response = await client.post(
                f"/api/v1/investigations/{session_id}/{investigation_id}/progress",
                json={
                    "stage": 1,
                    "player_response": "This is my response to the investigation",
                    "mentor_perspectives_viewed": ["marcus"]
                },
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "investigation" in data
            assert data["investigation"]["current_stage"] >= 1
    
    async def test_get_mentor_perspectives(self, client, auth_headers, session_id):
        """Test getting mentor perspectives for an investigation stage"""
        # First discover an investigation
        available_response = await client.get(
            f"/api/v1/investigations/{session_id}/available",
            headers=auth_headers
        )
        available = available_response.json()["available_investigations"]
        
        if len(available) > 0:
            investigation_id = available[0]["investigation_id"]
            
            # Discover it
            await client.post(
                f"/api/v1/investigations/{session_id}/discover",
                json={"investigation_id": investigation_id},
                headers=auth_headers
            )
            
            # Get mentor perspectives
            response = await client.get(
                f"/api/v1/investigations/{session_id}/{investigation_id}/mentor-perspectives?stage=1",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "perspectives" in data
            assert isinstance(data["perspectives"], dict)

