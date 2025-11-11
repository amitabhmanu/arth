import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from uuid import uuid4


# Override database dependency for tests
async def override_get_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
class TestProfileEndpoints:
    """Integration tests for profile endpoints"""
    
    @pytest.fixture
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
    
    @pytest.fixture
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
    
    async def test_get_profile_not_found(self, auth_token, session_id):
        """Test getting a profile that doesn't exist"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            assert response.status_code == 404
    
    async def test_analyze_choice_creates_profile(self, auth_token, session_id):
        """Test that analyze_choice creates a profile if none exists"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I control my actions and responses",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert "impact" in data
            assert "alignment_changes" in data["impact"]
            assert "stoicism" in data["impact"]["alignment_changes"]
            assert data["impact"]["alignment_changes"]["stoicism"] > 0
    
    async def test_get_profile_after_analysis(self, auth_token, session_id):
        """Test getting a profile after analyzing a choice"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Analyze a choice
            await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I control my actions",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            
            # Get profile
            response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert "alignment_scores" in data
            assert "stoicism" in data["alignment_scores"]
            assert data["alignment_scores"]["stoicism"] > 0
    
    async def test_analyze_choice_updates_existing_profile(self, auth_token, session_id):
        """Test that analyze_choice updates an existing profile"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # First choice
            response1 = await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I control my actions",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            initial_stoicism = response1.json()["impact"]["alignment_changes"]["stoicism"]
            
            # Second choice
            response2 = await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I accept what I cannot control",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            
            # Get profile
            profile_response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            profile = profile_response.json()
            # Check that stoicism score increased
            assert profile["alignment_scores"]["stoicism"] >= initial_stoicism
    
    async def test_analyze_choice_detects_pattern(self, auth_token, session_id):
        """Test that analyze_choice detects choice patterns"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            response = await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I focus on what I can control",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            assert response.status_code == 200
            data = response.json()
            assert "impact" in data
            assert "pattern_detected" in data["impact"]
            
            # Check profile has pattern
            profile_response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            profile = profile_response.json()
            assert len(profile["choice_patterns"]) > 0
    
    async def test_analyze_choice_tracks_pattern_frequency(self, auth_token, session_id):
        """Test that choice patterns track frequency"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Make same choice multiple times
            for _ in range(3):
                await client.post(
                    f"/api/v1/profile/{session_id}/analyze-choice",
                    json={
                        "choice_text": "I focus on what I can control",
                        "choice_type": "guided",
                        "context": "dialogue_with_marcus",
                        "mentor_id": "marcus"
                    },
                    headers=headers
                )
            
            profile_response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            profile = profile_response.json()
            pattern = next((p for p in profile["choice_patterns"] if p["pattern"] == "focus_on_control"), None)
            assert pattern is not None
            assert pattern["frequency"] == 3
    
    async def test_profile_dominant_traditions(self, auth_token, session_id):
        """Test that dominant traditions are calculated correctly"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Add stoic alignment
            await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I control my actions",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            
            # Add buddhist alignment
            await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I accept impermanence",
                    "choice_type": "guided",
                    "context": "dialogue_with_kenji",
                    "mentor_id": "kenji"
                },
                headers=headers
            )
            
            profile_response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            profile = profile_response.json()
            assert len(profile["dominant_traditions"]) > 0
            assert len(profile["dominant_traditions"]) <= 3
    
    async def test_analyze_choice_different_mentors(self, auth_token, session_id):
        """Test that choices with different mentors affect alignment differently"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            # Stoic choice
            await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I control my actions",
                    "choice_type": "guided",
                    "context": "dialogue_with_marcus",
                    "mentor_id": "marcus"
                },
                headers=headers
            )
            
            # Buddhist choice
            await client.post(
                f"/api/v1/profile/{session_id}/analyze-choice",
                json={
                    "choice_text": "I accept impermanence",
                    "choice_type": "guided",
                    "context": "dialogue_with_kenji",
                    "mentor_id": "kenji"
                },
                headers=headers
            )
            
            profile_response = await client.get(
                f"/api/v1/profile/{session_id}",
                headers=headers
            )
            profile = profile_response.json()
            assert profile["alignment_scores"]["stoicism"] > 0
            assert profile["alignment_scores"]["buddhism"] > 0

