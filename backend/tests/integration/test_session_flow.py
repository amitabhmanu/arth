import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base


# Override database dependency for tests
async def override_get_db():
    # Ensure tables exist
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
async def test_create_and_list_sessions():
    """Test creating and listing sessions"""
    import uuid
    # Create a user first using the test database with unique username
    unique_username = f"testuser_{uuid.uuid4().hex[:8]}"
    async with TestSessionLocal() as test_session:
        auth_service = AuthService(test_session)
        user, token = await auth_service.register_user(
            username=unique_username,
            email=f"{unique_username}@example.com",
            password="password123"
        )
        await test_session.commit()
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        headers = {"Authorization": f"Bearer {token}"}
        
        # Create session
        create_response = await client.post(
            "/api/v1/sessions",
            json={"session_name": "Test Journey"},
            headers=headers
        )
        assert create_response.status_code == 201
        session_id = create_response.json()["id"]
        
        # List sessions
        list_response = await client.get("/api/v1/sessions", headers=headers)
        assert list_response.status_code == 200
        sessions = list_response.json()
        assert len(sessions) == 1
        assert sessions[0]["id"] == session_id

