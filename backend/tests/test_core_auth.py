"""
Tests for authentication core utilities.
"""
import pytest
from fastapi import HTTPException
from httpx import AsyncClient

from app.core.auth import get_current_user
from app.core.security import create_access_token
from app.models.user import User


@pytest.mark.asyncio
async def test_get_current_user_invalid_token_format(
    client: AsyncClient,
) -> None:
    """Test getting current user with malformed token."""
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': 'Bearer invalid.token.format'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_expired_token(
    client: AsyncClient,
    test_user: User,
    test_db,
) -> None:
    """Test getting current user with expired token."""
    from datetime import timedelta
    
    # Create an expired token (negative expiration)
    expired_token = create_access_token(
        data={'sub': str(test_user.id)},
        expires_delta=timedelta(seconds=-1),  # Expired 1 second ago
    )
    
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {expired_token}'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_nonexistent_user(
    client: AsyncClient,
) -> None:
    """Test getting current user with token for non-existent user."""
    # Create token for user ID that doesn't exist
    fake_token = create_access_token(
        data={'sub': '99999'},  # Non-existent user ID
        expires_delta=None,
    )
    
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {fake_token}'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_missing_sub(
    client: AsyncClient,
) -> None:
    """Test getting current user with token missing 'sub' claim."""
    # Create token without 'sub' claim
    token_without_sub = create_access_token(
        data={},  # No 'sub' claim
        expires_delta=None,
    )
    
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {token_without_sub}'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_success(
    client: AsyncClient,
    test_user: User,
) -> None:
    """Test successfully getting current user with valid token."""
    # Create valid token
    valid_token = create_access_token(
        data={'sub': str(test_user.id)},
        expires_delta=None,
    )
    
    response = await client.get(
        '/api/auth/me',
        headers={'Authorization': f'Bearer {valid_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == test_user.id
    assert data['username'] == test_user.username

