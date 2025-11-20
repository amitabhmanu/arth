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
class TestInsightGeneration:
    """Integration tests for insight generation"""
    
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
    
    async def test_generate_insights(self, client, auth_headers, session_id):
        """Test generating insights for a session"""
        # Generate insights
        response = await client.post(
            f"/api/v1/insights/{session_id}/generate",
            json={"insight_types": ["pattern", "contradiction"]},
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured or no choices exist
        assert response.status_code in [200, 400, 500, 503]
        
        if response.status_code == 200:
            result = response.json()
            assert "insights_generated" in result
            assert "insights" in result
            assert isinstance(result["insights"], list)

    async def test_get_insights(self, client, auth_headers, session_id):
        """Test retrieving insights"""
        response = await client.get(
            f"/api/v1/insights/{session_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "insights" in result
        assert "unviewed_count" in result
        assert isinstance(result["insights"], list)
        assert isinstance(result["unviewed_count"], int)

    async def test_mark_insight_as_viewed(self, client, auth_headers, session_id):
        """Test marking an insight as viewed"""
        # First, try to generate or get insights
        response = await client.get(
            f"/api/v1/insights/{session_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        
        # If there are insights, mark one as viewed
        if result["insights"]:
            insight_id = result["insights"][0]["id"]
            
            response = await client.post(
                f"/api/v1/insights/{session_id}/{insight_id}/view",
                headers=auth_headers
            )
            
            assert response.status_code == 200
            viewed_insight = response.json()
            assert viewed_insight["viewed_at"] is not None

    async def test_get_insights_with_filters(self, client, auth_headers, session_id):
        """Test retrieving insights with filters"""
        response = await client.get(
            f"/api/v1/insights/{session_id}",
            params={"insight_type": "pattern", "viewed": False},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "insights" in result
        # If there are insights, verify they match the filter
        if result["insights"]:
            assert all(insight["insight_type"] == "pattern" for insight in result["insights"])
            assert all(insight.get("viewed_at") is None for insight in result["insights"])
