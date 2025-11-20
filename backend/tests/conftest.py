import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import StaticPool
from app.database.base import Base

# Import all models to ensure they're registered with Base
from app.models import user, session, dialogue, relationship, profile, choice  # noqa: F401
from app.models import world_state, region, time  # noqa: F401
from app.models import journal, insight, pattern_analysis, synthesis  # noqa: F401
from app.models import creation, legacy, npc  # noqa: F401 Phase 5 models
from app.models import philosophical_investigation  # noqa: F401 Philosophical challenges
from app.models import achievement, attention_progression  # noqa: F401 Phase 7 models
from app.models import memory, time_of_day, npc_schedule, investigation_discovery  # noqa: F401 Phase 9 models

# Import mock helpers
from tests.helpers.mock_llm_service import MockLLMService, create_mock_llm_service

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest_asyncio.fixture
async def db_session():
    """Create a test database session"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async with TestSessionLocal() as session:
        yield session
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def override_get_db(db_session):
    """Override the get_db dependency"""
    async def _get_db():
        yield db_session
    return _get_db


@pytest.fixture
def mock_llm_service():
    """Provide a mock LLM service for testing"""
    return create_mock_llm_service()

