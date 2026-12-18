from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import User
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
import pytest
import httpx
from tests.constants import VALID_USER, ANOTHER_VALID_USER, ADMIN_USER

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
    return VALID_USER.copy()


@pytest.fixture
def other_user_data():
    return ANOTHER_VALID_USER.copy()


@pytest.fixture
def admin_user_data():
    return ADMIN_USER.copy()


# Helpers for creating and logging in test users


async def create_user(client, data):
    response = await client.post("/users/", json=data)
    assert response.status_code == 201
    return response.json()


async def login(client, email, password):
    response = await client.post(
        "/users/token", data={"username": email, "password": password}
    )
    assert response.status_code == 200
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def created_user(client, user_data):
    return await create_user(client, user_data)


@pytest.fixture
async def auth_headers(client, user_data, created_user):
    return await login(client, user_data["email"], user_data["password"])


@pytest.fixture
async def created_other_user(client, other_user_data):
    return await create_user(client, other_user_data)


@pytest.fixture
async def other_auth_headers(client, other_user_data, created_other_user):
    return await login(client, other_user_data["email"], other_user_data["password"])


@pytest.fixture
async def created_admin(client, admin_user_data):
    user = await create_user(client, admin_user_data)
    async with TestSessionLocal() as session:
        db_user = await session.get(User, UUID(user["id"]))
        db_user.is_admin = True
        await session.commit()

    user["is_admin"] = True
    return user


@pytest.fixture
async def admin_headers(client, admin_user_data, created_admin):
    return await login(client, admin_user_data["email"], admin_user_data["password"])
