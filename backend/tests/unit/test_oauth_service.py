import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.oauth_service import OAuthService
from app.models.user import User
from app.database.repositories.user_repo import UserRepository


@pytest.mark.asyncio
async def test_authenticate_google_new_user(db_session):
    """Test Google OAuth authentication for new user"""
    oauth_service = OAuthService(db_session)
    
    # Mock Google OAuth response
    mock_google_user = {
        'id': 'google123',
        'email': 'test@example.com',
        'name': 'Test User'
    }
    
    with patch('app.services.oauth_service.settings') as mock_settings, \
         patch('app.services.oauth_service.AsyncOAuth2Client') as mock_client_class, \
         patch('httpx.AsyncClient') as mock_http:
        mock_settings.google_client_id = 'test_client_id'
        mock_settings.google_client_secret = 'test_client_secret'
        
        # Mock token exchange
        mock_client = AsyncMock()
        mock_client.fetch_token = AsyncMock(return_value={'access_token': 'token123'})
        mock_client_class.return_value = mock_client
        
        # Mock user info request
        mock_response = MagicMock()
        mock_response.json.return_value = mock_google_user
        mock_response.raise_for_status = MagicMock()
        mock_http.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
        
        user, token = await oauth_service.authenticate_google('code123', 'http://localhost/callback')
        
        assert user is not None
        assert user.email == 'test@example.com'
        assert user.oauth_provider == 'google'
        assert user.oauth_id == 'google123'
        assert token is not None


@pytest.mark.asyncio
async def test_authenticate_google_existing_email_links(db_session):
    """Test Google OAuth auto-links to existing account by email"""
    # Create existing user
    user_repo = UserRepository(db_session)
    existing_user = await user_repo.create(
        username='existing',
        email='test@example.com',
        password_hash='hash123'
    )
    
    oauth_service = OAuthService(db_session)
    
    mock_google_user = {
        'id': 'google123',
        'email': 'test@example.com',
        'name': 'Test User'
    }
    
    with patch('app.services.oauth_service.settings') as mock_settings, \
         patch('app.services.oauth_service.AsyncOAuth2Client') as mock_client_class, \
         patch('httpx.AsyncClient') as mock_http:
        mock_settings.google_client_id = 'test_client_id'
        mock_settings.google_client_secret = 'test_client_secret'
        
        mock_client = AsyncMock()
        mock_client.fetch_token = AsyncMock(return_value={'access_token': 'token123'})
        mock_client_class.return_value = mock_client
        
        mock_response = MagicMock()
        mock_response.json.return_value = mock_google_user
        mock_response.raise_for_status = MagicMock()
        mock_http.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
        
        user, token = await oauth_service.authenticate_google('code123', 'http://localhost/callback')
        
        # Should link to existing user
        assert user.id == existing_user.id
        assert user.oauth_provider == 'google'
        assert user.oauth_id == 'google123'


@pytest.mark.asyncio
async def test_authenticate_microsoft_new_user(db_session):
    """Test Microsoft OAuth authentication for new user"""
    oauth_service = OAuthService(db_session)
    
    mock_ms_user = {
        'id': 'ms123',
        'mail': 'test@example.com',
        'displayName': 'Test User'
    }
    
    with patch('app.services.oauth_service.settings') as mock_settings, \
         patch('app.services.oauth_service.AsyncOAuth2Client') as mock_client_class, \
         patch('httpx.AsyncClient') as mock_http:
        mock_settings.microsoft_client_id = 'test_client_id'
        mock_settings.microsoft_client_secret = 'test_client_secret'
        
        mock_client = AsyncMock()
        mock_client.fetch_token = AsyncMock(return_value={'access_token': 'token123'})
        mock_client_class.return_value = mock_client
        
        mock_response = MagicMock()
        mock_response.json.return_value = mock_ms_user
        mock_response.raise_for_status = MagicMock()
        mock_http.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
        
        user, token = await oauth_service.authenticate_microsoft('code123', 'http://localhost/callback')
        
        assert user is not None
        assert user.email == 'test@example.com'
        assert user.oauth_provider == 'microsoft'
        assert user.oauth_id == 'ms123'
        assert token is not None


@pytest.mark.asyncio
async def test_oauth_error_handling(db_session):
    """Test OAuth error handling"""
    oauth_service = OAuthService(db_session)
    
    with patch('app.services.oauth_service.settings') as mock_settings, \
         patch('app.services.oauth_service.AsyncOAuth2Client') as mock_client_class:
        mock_settings.google_client_id = 'test_client_id'
        mock_settings.google_client_secret = 'test_client_secret'
        mock_client = AsyncMock()
        mock_client.fetch_token = AsyncMock(side_effect=Exception('OAuth error'))
        mock_client_class.return_value = mock_client
        
        with pytest.raises(ValueError, match='OAuth authentication failed'):
            await oauth_service.authenticate_google('code123', 'http://localhost/callback')

