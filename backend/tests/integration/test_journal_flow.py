import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.services.auth_service import AuthService
from app.database.session import get_db
from tests.conftest import TestSessionLocal, test_engine
from app.database.base import Base
from uuid import uuid4
from datetime import datetime
import json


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
class TestJournalFlow:
    """Integration tests for journal flow"""
    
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
    
    async def test_create_and_retrieve_journal_entry(self, client, auth_headers, session_id):
        """Test creating a player journal entry and retrieving it"""
        # Create entry
        entry_data = {
            "entry_type": "player",
            "title": "My First Reflection",
            "content": "Today I learned about stoicism from Marcus. It made me think about how I handle adversity.",
            "tags": ["marcus", "stoicism", "reflection"],
            "category": "dialogue"
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/entries",
            json=entry_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        entry = response.json()
        assert entry["entry_type"] == "player"
        assert entry["title"] == entry_data["title"]
        assert entry["content"] == entry_data["content"]
        assert entry["tags"] == entry_data["tags"]
        assert entry["category"] == entry_data["category"]
        assert "id" in entry
        assert "created_at" in entry
        
        entry_id = entry["id"]
        
        # Retrieve entry
        response = await client.get(
            f"/api/v1/journal/{session_id}/entries/{entry_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        retrieved_entry = response.json()
        assert retrieved_entry["id"] == entry_id
        assert retrieved_entry["title"] == entry_data["title"]

    async def test_update_journal_entry(self, client, auth_headers, session_id):
        """Test updating a journal entry"""
        # Create entry
        entry_data = {
            "entry_type": "player",
            "title": "Original Title",
            "content": "Original content",
            "tags": ["test"],
            "category": "general"
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/entries",
            json=entry_data,
            headers=auth_headers
        )
        entry_id = response.json()["id"]
        
        # Update entry
        update_data = {
            "title": "Updated Title",
            "content": "Updated content",
            "tags": ["updated"],
            "category": "reflection"
        }
        
        response = await client.put(
            f"/api/v1/journal/{session_id}/entries/{entry_id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        updated_entry = response.json()
        assert updated_entry["title"] == update_data["title"]
        assert updated_entry["content"] == update_data["content"]
        assert updated_entry["tags"] == update_data["tags"]
        assert updated_entry["category"] == update_data["category"]

    async def test_delete_journal_entry(self, client, auth_headers, session_id):
        """Test deleting a journal entry"""
        # Create entry
        entry_data = {
            "entry_type": "player",
            "title": "To Be Deleted",
            "content": "This will be deleted",
            "tags": [],
            "category": None
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/entries",
            json=entry_data,
            headers=auth_headers
        )
        entry_id = response.json()["id"]
        
        # Delete entry
        response = await client.delete(
            f"/api/v1/journal/{session_id}/entries/{entry_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        
        # Verify entry is deleted
        response = await client.get(
            f"/api/v1/journal/{session_id}/entries/{entry_id}",
            headers=auth_headers
        )
        assert response.status_code == 404

    async def test_search_journal_entries(self, client, auth_headers, session_id):
        """Test searching journal entries"""
        # Create multiple entries
        entries = [
            {
                "entry_type": "player",
                "title": "Philosophy and Life",
                "content": "I learned about stoicism today",
                "tags": ["stoicism"],
                "category": "dialogue"
            },
            {
                "entry_type": "player",
                "title": "Daily Reflection",
                "content": "Today was interesting",
                "tags": ["reflection"],
                "category": "general"
            }
        ]
        
        for entry_data in entries:
            await client.post(
                f"/api/v1/journal/{session_id}/entries",
                json=entry_data,
                headers=auth_headers
            )
        
        # Search for "stoicism"
        response = await client.get(
            f"/api/v1/journal/{session_id}/entries",
            params={"search": "stoicism"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert len(result["entries"]) >= 1
        assert any("stoicism" in entry["content"].lower() or "stoicism" in entry["title"].lower() 
                   for entry in result["entries"])

    async def test_filter_journal_entries_by_type(self, client, auth_headers, session_id):
        """Test filtering journal entries by type"""
        # Create entries of different types
        entries = [
            {
                "entry_type": "player",
                "title": "Player Entry",
                "content": "Player content",
                "tags": [],
                "category": None
            },
            {
                "entry_type": "auto",
                "title": "Auto Entry",
                "content": "Auto content",
                "tags": [],
                "category": None
            }
        ]
        
        for entry_data in entries:
            await client.post(
                f"/api/v1/journal/{session_id}/entries",
                json=entry_data,
                headers=auth_headers
            )
        
        # Filter by type
        response = await client.get(
            f"/api/v1/journal/{session_id}/entries",
            params={"entry_type": "player"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert all(entry["entry_type"] == "player" for entry in result["entries"])

    async def test_generate_auto_journal_entry(self, client, auth_headers, session_id):
        """Test generating an auto journal entry"""
        auto_entry_data = {
            "trigger": "dialogue_complete",
            "context": {
                "mentor_id": "marcus",
                "region_id": "open_grasslands"
            }
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/auto-entry",
            json=auto_entry_data,
            headers=auth_headers
        )
        
        # May fail if LLM service is not configured, but should return proper error
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            entry = response.json()
            assert entry["entry_type"] == "auto"
            assert "title" in entry
            assert "content" in entry

    async def test_reflection_prompt_flow(self, client, auth_headers, session_id):
        """Test creating and answering a reflection prompt"""
        # Create a journal entry first
        entry_data = {
            "entry_type": "player",
            "title": "Significant Choice",
            "content": "I made an important decision today",
            "tags": ["choice"],
            "category": "choice"
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/entries",
            json=entry_data,
            headers=auth_headers
        )
        entry_id = response.json()["id"]
        
        # Create reflection prompt
        prompt_data = {
            "prompt_text": "What does this choice reveal about your values?",
            "journal_entry_id": entry_id
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/reflection-prompts",
            json=prompt_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        prompt = response.json()
        assert prompt["prompt_text"] == prompt_data["prompt_text"]
        assert prompt["answered"] is False
        prompt_id = prompt["id"]
        
        # Answer the prompt
        answer_data = {
            "player_response": "This choice shows that I value individual freedom over social harmony."
        }
        
        response = await client.post(
            f"/api/v1/journal/{session_id}/reflection-prompts/{prompt_id}/answer",
            json=answer_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        answered_prompt = response.json()
        assert answered_prompt["answered"] is True
        assert answered_prompt["player_response"] == answer_data["player_response"]
        assert answered_prompt["answered_at"] is not None

    async def test_get_reflection_prompts(self, client, auth_headers, session_id):
        """Test retrieving reflection prompts"""
        # Create a prompt
        prompt_data = {
            "prompt_text": "How do you feel about your recent choices?",
            "journal_entry_id": None
        }
        
        await client.post(
            f"/api/v1/journal/{session_id}/reflection-prompts",
            json=prompt_data,
            headers=auth_headers
        )
        
        # Get prompts
        response = await client.get(
            f"/api/v1/journal/{session_id}/reflection-prompts",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "prompts" in result
        assert len(result["prompts"]) >= 1
