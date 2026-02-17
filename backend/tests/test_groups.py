"""
Tests for group management endpoints.
"""
import pytest
from httpx import AsyncClient

from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_create_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
) -> None:
    """Test creating a group."""
    response = await client.post(
        '/api/groups/',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'name': 'Test Group',
            'description': 'Test Description',
        },
    )
    assert response.status_code == 201  # Created status
    data = response.json()
    assert data['name'] == 'Test Group'
    assert data['description'] == 'Test Description'
    assert len(data['members']) == 1
    assert data['members'][0]['user_id'] == test_user.id
    assert data['members'][0]['role'] == 'admin'


@pytest.mark.asyncio
async def test_create_group_no_auth(client: AsyncClient) -> None:
    """Test creating a group without authentication."""
    response = await client.post(
        '/api/groups/',
        json={'name': 'Test Group'},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_list_groups(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test listing user's groups."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.get(
        '/api/groups/',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any(g['name'] == 'Test Group' for g in data)


@pytest.mark.asyncio
async def test_get_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting group details."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.get(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'Test Group'
    assert len(data['members']) == 1


@pytest.mark.asyncio
async def test_get_group_not_member(
    client: AsyncClient,
    auth_token: str,
    test_user2: User,
    test_db,
) -> None:
    """Test getting group details when not a member."""
    # Create a group with test_user2
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user2.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Try to access with test_user (not a member)
    response = await client.get(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test updating a group (admin only)."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.put(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'name': 'Updated Group',
            'description': 'Updated Description',
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'Updated Group'
    assert data['description'] == 'Updated Description'


@pytest.mark.asyncio
async def test_add_member(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test adding a member to a group."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'username': test_user2.username},
    )
    assert response.status_code == 201  # Created status
    data = response.json()
    assert data['user_id'] == test_user2.id
    assert data['role'] == 'member'


@pytest.mark.asyncio
async def test_add_member_not_admin(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test adding a member when not admin."""
    # Create a group with test_user2 as admin
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add test_user as member (not admin)
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Try to add another member (should fail - not admin)
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'username': 'someuser'},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_delete_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test deleting a group (admin only)."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_group_not_admin(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test deleting a group when not admin."""
    # Create a group with test_user2 as admin
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add test_user as member (not admin)
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_group_not_found(
    client: AsyncClient,
    auth_token: str,
) -> None:
    """Test getting a non-existent group."""
    response = await client.get(
        '/api/groups/99999',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 403  # Not a member


@pytest.mark.asyncio
async def test_update_group_not_admin(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test updating a group when not admin."""
    # Create a group with test_user2 as admin
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add test_user as member (not admin)
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.put(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'name': 'Updated Group',
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_add_member_user_not_found(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test adding a member with non-existent user."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'username': 'nonexistent_user'},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_member_already_member(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test adding a member who is already a member."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    member2 = GroupMember(
        group_id=group.id,
        user_id=test_user2.id,
        role='member',
    )
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'username': test_user2.username},
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_remove_member(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test removing a member from a group."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    member2 = GroupMember(
        group_id=group.id,
        user_id=test_user2.id,
        role='member',
    )
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}/members/{test_user2.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_remove_member_not_admin(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test removing a member when not admin."""
    # Create a group with test_user2 as admin
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add test_user as member (not admin)
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}/members/{test_user2.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_remove_member_not_found(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test removing a member who is not a member."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}/members/{test_user2.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_add_member_by_email(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test adding a member by email."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'email': test_user2.email},
    )
    assert response.status_code == 201
    data = response.json()
    assert data['user_id'] == test_user2.id


@pytest.mark.asyncio
async def test_add_member_by_user_id(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test adding a member by user_id."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'user_id': test_user2.id},
    )
    assert response.status_code == 201
    data = response.json()
    assert data['user_id'] == test_user2.id


@pytest.mark.asyncio
async def test_add_member_no_identifier(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test adding a member without providing identifier."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/members',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={},  # No identifier provided
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_remove_member_self(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test trying to remove yourself from a group."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    response = await client.delete(
        f'/api/groups/{group.id}/members/{test_user.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 400  # Cannot remove yourself


@pytest.mark.asyncio
async def test_update_group_partial(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test updating a group with partial data."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Update only name
    response = await client.put(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'name': 'Updated Name'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['name'] == 'Updated Name'
    assert data['description'] == 'Test'  # Should remain unchanged
    
    # Update only description (need to include name as it's required)
    response = await client.put(
        f'/api/groups/{group.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={'name': 'Updated Name', 'description': 'Updated Description'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['description'] == 'Updated Description'
    assert data['name'] == 'Updated Name'

