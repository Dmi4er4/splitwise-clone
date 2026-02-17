"""
Pytest configuration and fixtures.
"""
import asyncio
from typing import AsyncGenerator, Generator

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.core.security import get_password_hash


# Test database URL (in-memory SQLite)
TEST_DATABASE_URL = 'sqlite+aiosqlite:///:memory:'


@pytest.fixture(scope='session')
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope='function')
async def test_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Create a test database session.
    
    Yields:
        AsyncSession: Test database session
    """
    # Create test engine
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session factory
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    # Create session
    async with async_session_maker() as session:
        yield session
    
    # Drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture
async def client(test_db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create a test client with test database override.
    
    Args:
        test_db: Test database session
        
    Yields:
        AsyncClient: Test HTTP client
    """
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield test_db
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(app=app, base_url='http://test') as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(test_db: AsyncSession) -> User:
    """
    Create a test user.
    
    Args:
        test_db: Test database session
        
    Returns:
        User: Created test user
    """
    user = User(
        username='testuser',
        email='test@example.com',
        hashed_password=get_password_hash('testpassword123'),
        full_name='Test User',
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
async def test_user2(test_db: AsyncSession) -> User:
    """
    Create a second test user.
    
    Args:
        test_db: Test database session
        
    Returns:
        User: Created test user
    """
    user = User(
        username='testuser2',
        email='test2@example.com',
        hashed_password=get_password_hash('testpassword123'),
        full_name='Test User 2',
    )
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
async def auth_token(client: AsyncClient, test_user: User) -> str:
    """
    Get authentication token for test user.
    
    Args:
        client: Test HTTP client
        test_user: Test user
        
    Returns:
        str: JWT token
    """
    response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    assert response.status_code == 200
    return response.json()['access_token']

