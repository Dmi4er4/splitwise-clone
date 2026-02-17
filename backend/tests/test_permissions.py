"""
Tests for permission checking utilities.
"""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotGroupAdminError, NotGroupMemberError
from app.core.permissions import is_group_admin, is_group_member
from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_is_group_member_success(
    test_db: AsyncSession,
    test_user: User,
) -> None:
    """Test checking group membership when user is a member."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add user as member
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Check membership
    result = await is_group_member(group.id, test_user.id, test_db)
    
    assert result is not None
    assert result.user_id == test_user.id
    assert result.group_id == group.id


@pytest.mark.asyncio
async def test_is_group_member_not_member(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test checking group membership when user is not a member."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add only test_user as member
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Try to check membership for test_user2 (not a member)
    with pytest.raises(NotGroupMemberError):
        await is_group_member(group.id, test_user2.id, test_db)


@pytest.mark.asyncio
async def test_is_group_admin_success(
    test_db: AsyncSession,
    test_user: User,
) -> None:
    """Test checking admin status when user is an admin."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add user as admin
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Check admin status
    result = await is_group_admin(group.id, test_user.id, test_db)
    
    assert result is not None
    assert result.user_id == test_user.id
    assert result.role == 'admin'


@pytest.mark.asyncio
async def test_is_group_admin_not_admin(
    test_db: AsyncSession,
    test_user: User,
) -> None:
    """Test checking admin status when user is not an admin."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add user as member (not admin)
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='member',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Try to check admin status
    with pytest.raises(NotGroupAdminError):
        await is_group_admin(group.id, test_user.id, test_db)


@pytest.mark.asyncio
async def test_is_group_admin_not_member(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test checking admin status when user is not a member."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Add only test_user as member
    member = GroupMember(
        group_id=group.id,
        user_id=test_user.id,
        role='admin',
    )
    test_db.add(member)
    await test_db.commit()
    
    # Try to check admin status for test_user2 (not a member)
    with pytest.raises(NotGroupMemberError):
        await is_group_admin(group.id, test_user2.id, test_db)

