import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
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
async def test_google_oauth_redirect():
    """Test Google OAuth redirect endpoint"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=False) as client:
        response = await client.get("/api/v1/auth/oauth/google")
        
        # Should redirect to Google
        assert response.status_code == 307 or response.status_code == 302
        assert "accounts.google.com" in response.headers.get("location", "")


@pytest.mark.asyncio
async def test_microsoft_oauth_redirect():
    """Test Microsoft OAuth redirect endpoint"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=False) as client:
        response = await client.get("/api/v1/auth/oauth/microsoft")
        
        # Should redirect to Microsoft
        assert response.status_code == 307 or response.status_code == 302
        assert "login.microsoftonline.com" in response.headers.get("location", "")


@pytest.mark.asyncio
async def test_oauth_callback_without_code():
    """Test OAuth callback without code parameter"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test", follow_redirects=False) as client:
        response = await client.get("/api/v1/auth/oauth/google/callback")
        
        # Should return error
        assert response.status_code in [400, 422]


@pytest.mark.asyncio
async def test_oauth_not_configured():
    """Test OAuth redirect when not configured"""
    from app.config import settings
    original_id = settings.google_client_id
    
    try:
        # Temporarily clear client ID
        settings.google_client_id = ""
        
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/api/v1/auth/oauth/google")
            
            # Should return service unavailable
            assert response.status_code == 503
    finally:
        settings.google_client_id = original_id

