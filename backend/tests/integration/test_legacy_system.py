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
class TestLegacySystem:
    """Integration tests for Legacy system"""
    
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
    
    async def test_create_legacy_item(self, auth_token, test_session_id):
        """Test creating a legacy item"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                f"/api/v1/legacy/{test_session_id}",
                json={
                    "legacy_type": "creation",
                    "title": "Test Legacy",
                    "description": "A test legacy item",
                    "impact_data": {"reach": 10, "depth": 5}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["legacy_type"] == "creation"
            assert "persistence_score" in data
    
    async def test_get_legacy_items(self, auth_token, test_session_id):
        """Test getting legacy items for a session"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/legacy/{test_session_id}",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "legacy_items" in data
            assert isinstance(data["legacy_items"], list)
    
    async def test_calculate_mutation(self, auth_token, test_session_id):
        """Test calculating legacy mutation"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First create a legacy item
            create_response = await client.post(
                f"/api/v1/legacy/{test_session_id}",
                json={
                    "legacy_type": "creation",
                    "title": "Test Legacy",
                    "description": "A test legacy item",
                    "impact_data": {"reach": 10}
                },
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            legacy_id = create_response.json()["id"]
            
            # Then calculate mutation
            response = await client.post(
                f"/api/v1/legacy/{test_session_id}/{legacy_id}/mutation",
                json={"time_passed_days": 30},
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "mutation" in data
            assert "new_persistence_score" in data
    
    async def test_get_legacy_impact(self, auth_token, test_session_id):
        """Test getting legacy impact summary"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/api/v1/legacy/{test_session_id}/impact",
                headers={"Authorization": f"Bearer {auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "total_legacy_items" in data
            assert "average_persistence" in data

