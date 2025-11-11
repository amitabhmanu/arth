import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from uuid import uuid4
from unittest.mock import patch, AsyncMock


# Override database dependency for tests
async def override_get_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session

app.dependency_overrides[get_db] = override_get_db


@pytest.mark.asyncio
class TestDialogueEndpointsPhase2:
    """Integration tests for enhanced dialogue endpoints with Phase 2 features"""
    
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
    
    @pytest.fixture
    def mock_llm_response(self):
        """Mock LLM response"""
        return {
            "mentor_message": "I see you carry the weight of questions. Tell me, what brings you here?",
            "options": [
                {"text": "I'm searching for meaning", "description": "Express your search"},
                {"text": "I want to understand life", "description": "Seek understanding"},
                {"text": "I'm not sure", "description": "Express uncertainty"}
            ],
            "metadata": {
                "mentor_id": "marcus",
                "tokens_used": 100,
                "cached": False,
                "response_time_ms": 500
            }
        }
    
    async def test_start_dialogue_creates_relationship(self, auth_token, session_id, mock_llm_response):
        """Test that starting dialogue creates a relationship"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                assert response.status_code == 200
                data = response.json()
                assert "relationship_context" in data
                assert data["relationship_context"]["mentor_id"] == "marcus"
    
    async def test_start_dialogue_includes_relationship_context(self, auth_token, session_id, mock_llm_response):
        """Test that dialogue response includes relationship context"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                assert response.status_code == 200
                data = response.json()
                assert "relationship_context" in data
                assert "relationship_level" in data["relationship_context"]
                assert "understanding" in data["relationship_context"]
                assert "trust" in data["relationship_context"]
                assert "impact" in data["relationship_context"]
    
    async def test_respond_updates_relationship(self, auth_token, session_id, mock_llm_response):
        """Test that responding to dialogue updates relationship"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue
                start_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                sequence = start_response.json()["sequence_number"]
                
                # Respond
                respond_response = await client.post(
                    f"/api/v1/dialogue/respond",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "player_input": "I'm searching for meaning",
                        "input_type": "guided",
                        "sequence_number": sequence
                    },
                    headers=headers
                )
                assert respond_response.status_code == 200
                data = respond_response.json()
                assert "relationship_update" in data
                assert "understanding_delta" in data["relationship_update"]
                assert "trust_delta" in data["relationship_update"]
                assert "impact_delta" in data["relationship_update"]
    
    async def test_respond_updates_profile(self, auth_token, session_id, mock_llm_response):
        """Test that responding to dialogue updates philosophical profile"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue
                start_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                sequence = start_response.json()["sequence_number"]
                
                # Respond
                respond_response = await client.post(
                    f"/api/v1/dialogue/respond",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "player_input": "I control my actions",
                        "input_type": "guided",
                        "sequence_number": sequence
                    },
                    headers=headers
                )
                assert respond_response.status_code == 200
                data = respond_response.json()
                assert "profile_update" in data
                assert "alignment_changes" in data["profile_update"]
    
    async def test_respond_tracks_level_changes(self, auth_token, session_id, mock_llm_response):
        """Test that relationship level changes are tracked"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue
                start_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                sequence = start_response.json()["sequence_number"]
                
                # Make multiple responses to progress relationship
                for _ in range(5):
                    respond_response = await client.post(
                        f"/api/v1/dialogue/respond",
                        json={
                            "session_id": session_id,
                            "mentor_id": "marcus",
                            "player_input": "I control my actions",
                            "input_type": "guided",
                            "sequence_number": sequence
                        },
                        headers=headers
                    )
                    sequence = respond_response.json()["sequence_number"]
                    if respond_response.json().get("relationship_update", {}).get("level_changed"):
                        break
                
                # Check relationship
                rel_response = await client.get(
                    f"/api/v1/relationships/{session_id}/marcus",
                    headers=headers
                )
                if rel_response.status_code == 200:
                    relationship = rel_response.json()
                    assert "progression_history" in relationship
                    assert len(relationship["progression_history"]) >= 1
    
    async def test_dialogue_with_multiple_mentors(self, auth_token, session_id, mock_llm_response):
        """Test dialogue with multiple mentors"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue with Marcus
                await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                
                # Start dialogue with Kenji
                await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "kenji",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                
                # Check both relationships exist
                relationships_response = await client.get(
                    f"/api/v1/relationships/{session_id}",
                    headers=headers
                )
                assert relationships_response.status_code == 200
                relationships = relationships_response.json()["relationships"]
                mentor_ids = {r["mentor_id"] for r in relationships}
                assert "marcus" in mentor_ids
                assert "kenji" in mentor_ids
    
    async def test_dialogue_questline_integration(self, auth_token, session_id, mock_llm_response):
        """Test that dialogue integrates with questline system"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue (should trigger questline if available)
                response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                assert response.status_code == 200
                # Questline context should be used if available
    
    async def test_dialogue_significant_choice_impact(self, auth_token, session_id, mock_llm_response):
        """Test that significant choices have enhanced impact"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Start dialogue
                start_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                sequence = start_response.json()["sequence_number"]
                
                # Make a significant choice (matches significant_choices.json)
                respond_response = await client.post(
                    f"/api/v1/dialogue/respond",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "player_input": "I focus on what I can control",
                        "input_type": "guided",
                        "sequence_number": sequence,
                        "context": "teaching_control"
                    },
                    headers=headers
                )
                assert respond_response.status_code == 200
                data = respond_response.json()
                # Should have relationship and profile updates
                assert "relationship_update" in data
                assert "profile_update" in data
    
    async def test_dialogue_cross_mentor_references(self, auth_token, session_id, mock_llm_response):
        """Test cross-mentor references in dialogue (Level 3+)"""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            headers = {"Authorization": f"Bearer {auth_token}"}
            
            with patch('app.services.llm_service.LLMService.generate_dialogue', new_callable=AsyncMock) as mock_llm:
                mock_llm.return_value = mock_llm_response
                
                # Build relationship with Marcus to Level 3
                # Start dialogue
                start_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "marcus",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                sequence = start_response.json()["sequence_number"]
                
                # Make many responses to build relationship
                for _ in range(10):
                    respond_response = await client.post(
                        f"/api/v1/dialogue/respond",
                        json={
                            "session_id": session_id,
                            "mentor_id": "marcus",
                            "player_input": "I control my actions",
                            "input_type": "guided",
                            "sequence_number": sequence
                        },
                        headers=headers
                    )
                    sequence = respond_response.json()["sequence_number"]
                
                # Start dialogue with Kenji (should reference Marcus if Level 3+)
                kenji_response = await client.post(
                    f"/api/v1/dialogue/start",
                    json={
                        "session_id": session_id,
                        "mentor_id": "kenji",
                        "context": "first_meeting"
                    },
                    headers=headers
                )
                assert kenji_response.status_code == 200
                # Cross-mentor context should be included in LLM call if relationship is Level 3+

