from app.config import settings
from app.database import Base, get_db
from app.main import app
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
import pytest
import httpx

# None check for fail fast, if test URL missing tests will not proceed and never fall back to dev DB
if settings.test_database_url is None:
    raise RuntimeError("TEST_DATABASE_URL has not been set")

# Separate from app engine, NullPool stops connections being reused across test event loops
test_engine = create_async_engine(settings.test_database_url, poolclass=NullPool)

TestSessionLocal = async_sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


# Mirrors get_db in app/database.py but hands out test db sessions
async def override_get_db():
    async with TestSessionLocal() as session:
        yield session


@pytest.fixture(autouse=True)
async def setup_database():
    """Runs for every test: creates tables before, drops them after. Each test starts with empty db."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client():
    """HTTP client for app using test db via override_get_db. Overrides cleared afterwards."""
    app.dependency_overrides[get_db] = override_get_db
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
def user_data():
    return {
        "username": "testuser1",
        "email": "test-email@example.com",
        "password": "Testpassword@123",
    }
