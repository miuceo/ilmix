import pytest
import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.db.base import Base
from app.db.session import get_db
from app.main import app

# Test database in memory SQLite async
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

TestingSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def setup_test_db():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await test_engine.dispose()


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def admin_auth(client: AsyncClient) -> dict:
    reg_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Admin Tester",
            "email": "admintest@ilmix.com",
            "password": "Password123!",
            "role": "admin",
        },
    )
    assert reg_resp.status_code in (201, 400)

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "admintest@ilmix.com", "password": "Password123!"},
    )
    tokens = login_resp.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest_asyncio.fixture
async def instructor_auth(client: AsyncClient) -> dict:
    reg_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Instructor Tester",
            "email": "instructortest@ilmix.com",
            "password": "Password123!",
            "role": "instructor",
        },
    )
    assert reg_resp.status_code in (201, 400)

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "instructortest@ilmix.com", "password": "Password123!"},
    )
    tokens = login_resp.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}


@pytest_asyncio.fixture
async def student_auth(client: AsyncClient) -> dict:
    reg_resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Student Tester",
            "email": "studenttest@ilmix.com",
            "password": "Password123!",
            "role": "student",
        },
    )
    assert reg_resp.status_code in (201, 400)

    login_resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "studenttest@ilmix.com", "password": "Password123!"},
    )
    tokens = login_resp.json()
    return {"Authorization": f"Bearer {tokens['access_token']}"}
