"""
Tests for authentication endpoints.
"""
import pytest
from httpx import AsyncClient

from app.models.user import User


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient) -> None:
    """Test user registration."""
    response = await client.post(
        '/api/auth/register',
        json={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123',
            'full_name': 'New User',
        },
    )
    assert response.status_code == 201  # Created status
    data = response.json()
    assert data['username'] == 'newuser'
    assert data['email'] == 'newuser@example.com'
    assert 'password' not in data


@pytest.mark.asyncio
async def test_register_duplicate_username(client: AsyncClient, test_user: User) -> None:
    """Test registration with duplicate username."""
    response = await client.post(
        '/api/auth/register',
        json={
            'username': test_user.username,
            'email': 'different@example.com',
            'password': 'password123',
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient, test_user: User) -> None:
    """Test registration with duplicate email."""
    response = await client.post(
        '/api/auth/register',
        json={
            'username': 'differentuser',
            'email': test_user.email,
            'password': 'password123',
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_invalid_email(client: AsyncClient) -> None:
    """Test registration with invalid email."""
    response = await client.post(
        '/api/auth/register',
        json={
            'username': 'newuser',
            'email': 'invalid-email',
            'password': 'password123',
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user: User) -> None:
    """Test successful login."""
    response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    assert response.status_code == 200
    data = response.json()
    assert 'access_token' in data
    assert data['token_type'] == 'bearer'


@pytest.mark.asyncio
async def test_login_invalid_username(client: AsyncClient) -> None:
    """Test login with invalid username."""
    response = await client.post(
        '/api/auth/login',
        json={'username': 'nonexistent', 'password': 'password123'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_invalid_password(client: AsyncClient, test_user: User) -> None:
    """Test login with invalid password."""
    response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'wrongpassword'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, auth_token: str, test_user: User) -> None:
    """Test getting current user profile."""
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['username'] == test_user.username
    assert data['email'] == test_user.email


@pytest.mark.asyncio
async def test_get_current_user_no_token(client: AsyncClient) -> None:
    """Test getting current user without token."""
    response = await client.get('/api/auth/me')
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_current_user(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
) -> None:
    """Test updating current user profile."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'email': 'updated@example.com',
            'full_name': 'Updated Name',
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['email'] == 'updated@example.com'
    assert data['full_name'] == 'Updated Name'


@pytest.mark.asyncio
async def test_update_current_user_duplicate_email(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
) -> None:
    """Test updating current user profile with duplicate email."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'email': test_user2.email,
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_current_user_invalid_token(client: AsyncClient) -> None:
    """Test getting current user with invalid token."""
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': 'Bearer invalid-token'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_current_user_invalid_email(
    client: AsyncClient,
    auth_token: str,
) -> None:
    """Test updating current user profile with invalid email."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'email': 'invalid-email',
        },
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_current_user_only_full_name(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
) -> None:
    """Test updating current user profile with only full_name."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'full_name': 'New Full Name',
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['full_name'] == 'New Full Name'
    assert data['email'] == test_user.email  # Email should remain unchanged


@pytest.mark.asyncio
async def test_update_current_user_only_email(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
) -> None:
    """Test updating current user profile with only email."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'email': 'newemail@example.com',
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['email'] == 'newemail@example.com'
    assert data['full_name'] == test_user.full_name  # Full name should remain unchanged


@pytest.mark.asyncio
async def test_update_current_user_same_email(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
) -> None:
    """Test updating current user profile with same email."""
    response = await client.put(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'email': test_user.email,  # Same email
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['email'] == test_user.email


@pytest.mark.asyncio
async def test_get_current_user_profile(client: AsyncClient, auth_token: str, test_user: User) -> None:
    """Test getting current user profile via /me endpoint."""
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['username'] == test_user.username
    assert data['email'] == test_user.email
    assert 'password' not in data

