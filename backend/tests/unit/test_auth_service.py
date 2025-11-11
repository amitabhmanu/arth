import pytest
from app.services.auth_service import AuthService
from app.database.repositories.user_repo import UserRepository
from app.utils.security import verify_password


@pytest.mark.asyncio
async def test_register_user(db_session):
    service = AuthService(db_session)
    user, token = await service.register_user(
        username="testuser",
        email="test@example.com",
        password="password123"
    )
    
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert token is not None
    assert verify_password("password123", user.password_hash)


@pytest.mark.asyncio
async def test_register_duplicate_user(db_session):
    service = AuthService(db_session)
    await service.register_user(
        username="testuser",
        email="test@example.com",
        password="password123"
    )
    
    with pytest.raises(ValueError):
        await service.register_user(
            username="testuser",
            email="test2@example.com",
            password="password123"
        )


@pytest.mark.asyncio
async def test_authenticate_user(db_session):
    service = AuthService(db_session)
    await service.register_user(
        username="testuser",
        email="test@example.com",
        password="password123"
    )
    
    result = await service.authenticate_user("testuser", "password123")
    assert result is not None
    user, token = result
    assert user.username == "testuser"
    assert token is not None


@pytest.mark.asyncio
async def test_authenticate_invalid_password(db_session):
    service = AuthService(db_session)
    await service.register_user(
        username="testuser",
        email="test@example.com",
        password="password123"
    )
    
    result = await service.authenticate_user("testuser", "wrongpassword")
    assert result is None

