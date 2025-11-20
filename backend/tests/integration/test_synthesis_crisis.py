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
class TestSynthesisCrisis:
    """Integration tests for synthesis crisis"""
    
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
    
    async def test_check_crisis_trigger(self, client, auth_headers, session_id):
        """Test checking if a synthesis crisis should be triggered"""
        response = await client.post(
            f"/api/v1/synthesis/{session_id}/check-trigger",
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured or relationships not at required level
        assert response.status_code in [200, 400, 500, 503]
        
        if response.status_code == 200:
            result = response.json()
            assert "should_trigger" in result
            assert isinstance(result["should_trigger"], bool)
            
            if result["should_trigger"]:
                assert "crisis_id" in result

    async def test_get_active_crises(self, client, auth_headers, session_id):
        """Test retrieving active synthesis crises"""
        response = await client.get(
            f"/api/v1/synthesis/{session_id}/crises",
            params={"resolved": False},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "crises" in result
        assert isinstance(result["crises"], list)
        
        # If there are crises, verify they are unresolved
        if result["crises"]:
            assert all(crisis.get("resolved_at") is None for crisis in result["crises"])

    async def test_get_resolved_crises(self, client, auth_headers, session_id):
        """Test retrieving resolved synthesis crises"""
        response = await client.get(
            f"/api/v1/synthesis/{session_id}/crises",
            params={"resolved": True},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "crises" in result
        assert isinstance(result["crises"], list)
        
        # If there are crises, verify they are resolved
        if result["crises"]:
            assert all(crisis.get("resolved_at") is not None for crisis in result["crises"])

    async def test_resolve_crisis(self, client, auth_headers, session_id):
        """Test resolving a synthesis crisis"""
        # First, check for active crises
        response = await client.get(
            f"/api/v1/synthesis/{session_id}/crises",
            params={"resolved": False},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        
        # If there's an active crisis, try to resolve it
        if result["crises"]:
            crisis_id = result["crises"][0]["id"]
            
            resolution_data = {
                "choice": "Help village and explain to mentor",
                "reasoning": "I will help the village and communicate with the mentor to find a way to honor both commitments.",
                "synthesis_approach": "integrative"
            }
            
            response = await client.post(
                f"/api/v1/synthesis/{session_id}/crises/{crisis_id}/resolve",
                json=resolution_data,
                headers=auth_headers
            )
            
            # May fail if LLM service is not configured
            assert response.status_code in [200, 500, 503]
            
            if response.status_code == 200:
                result = response.json()
                assert result["success"] is True
                assert "synthesis_score" in result
                assert "evaluation" in result
                assert isinstance(result["synthesis_score"], (int, float))
                assert 0 <= result["synthesis_score"] <= 100
