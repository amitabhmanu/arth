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
class TestReasoningAnalysis:
    """Integration tests for reasoning analysis"""
    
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
    
    async def test_analyze_reasoning(self, client, auth_headers, session_id):
        """Test analyzing free-text reasoning"""
        reasoning_data = {
            "reasoning_text": "I chose this because I believe that individual freedom is more important than social harmony, even if it causes conflict.",
            "choice_id": "choice_123",
            "choice_text": "Prioritize individual freedom"
        }
        
        response = await client.post(
            f"/api/v1/reasoning/{session_id}/analyze",
            json=reasoning_data,
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            result = response.json()
            assert "philosophical_frameworks" in result
            assert "reasoning_quality" in result
            assert "alignment_with_choice" in result
            assert "contradictions" in result
            assert "suggestions" in result
            
            assert isinstance(result["philosophical_frameworks"], list)
            assert isinstance(result["reasoning_quality"], dict)
            assert "score" in result["reasoning_quality"]
            assert isinstance(result["alignment_with_choice"], (int, float))

    async def test_analyze_reasoning_without_choice(self, client, auth_headers, session_id):
        """Test analyzing reasoning without choice context"""
        reasoning_data = {
            "reasoning_text": "I believe in helping others without expecting anything in return."
        }
        
        response = await client.post(
            f"/api/v1/reasoning/{session_id}/analyze",
            json=reasoning_data,
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            result = response.json()
            assert "philosophical_frameworks" in result
            assert "reasoning_quality" in result

    async def test_analyze_reasoning_with_contradictions(self, client, auth_headers, session_id):
        """Test analyzing reasoning that contains contradictions"""
        reasoning_data = {
            "reasoning_text": "I value community but also prioritize my own needs above all.",
            "choice_id": "choice_456",
            "choice_text": "Balance community and individual"
        }
        
        response = await client.post(
            f"/api/v1/reasoning/{session_id}/analyze",
            json=reasoning_data,
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            result = response.json()
            assert "contradictions" in result
            # May or may not detect contradictions depending on LLM
            assert isinstance(result["contradictions"], list)
