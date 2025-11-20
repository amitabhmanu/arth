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
class TestNPCSystem:
    """Integration tests for NPC interaction system"""
    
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
    
    async def test_create_npc(self, auth_token, test_session_id):
        """Test creating an NPC"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                f"/api/v1/npcs/{test_session_id}",
                json={
                    "npc_id": "merchant_1",
                    "name": "Test Merchant",
                    "npc_type": "merchant",
                    "personality": {"trait": "friendly", "mood": "cheerful"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["npc_id"] == "merchant_1"
            assert data["npc_type"] == "merchant"
    
    async def test_get_npcs(self, auth_token, test_session_id):
        """Test getting NPCs for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First create an NPC
            await client.post(
                f"/api/v1/npcs/{test_session_id}",
                json={
                    "npc_id": "scholar_1",
                    "name": "Test Scholar",
                    "npc_type": "scholar"
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            response = await client.get(
                f"/api/v1/npcs/{test_session_id}",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "npcs" in data
            assert len(data["npcs"]) > 0
    
    async def test_simulate_npc_dialogue(self, auth_token, test_session_id):
        """Test simulating NPC-to-NPC dialogue"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # Create two NPCs
            npc1_response = await client.post(
                f"/api/v1/npcs/{test_session_id}",
                json={
                    "npc_id": "npc_1",
                    "name": "NPC One",
                    "npc_type": "merchant",
                    "personality": {"trait": "friendly"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            npc2_response = await client.post(
                f"/api/v1/npcs/{test_session_id}",
                json={
                    "npc_id": "npc_2",
                    "name": "NPC Two",
                    "npc_type": "scholar",
                    "personality": {"trait": "curious"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            npc1_id = npc1_response.json()["id"]
            npc2_id = npc2_response.json()["id"]
            
            # Simulate dialogue
            response = await client.post(
                f"/api/v1/npcs/{test_session_id}/simulate-dialogue",
                json={
                    "npc1_id": npc1_id,
                    "npc2_id": npc2_id,
                    "context": {"location": "marketplace"}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "dialogue" in data
            assert "interaction_id" in data
    
    async def test_get_relationship_network(self, auth_token, test_session_id):
        """Test getting NPC relationship network"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/npcs/{test_session_id}/network",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "npcs" in data
            assert "relationships" in data
            assert "total_npcs" in data
            assert "total_relationships" in data
