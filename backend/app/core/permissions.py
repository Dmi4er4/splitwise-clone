"""
Permission checking utilities for groups.
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotGroupAdminError, NotGroupMemberError
from app.models.group import Group, GroupMember


async def is_group_member(
    group_id: int,
    user_id: int,
    db: AsyncSession,
) -> GroupMember:
    """
    Check if user is a member of a group.
    
    Args:
        group_id: Group ID
        user_id: User ID
        db: Database session
        
    Returns:
        GroupMember if user is a member
        
    Raises:
        NotGroupMemberError: If user is not a member
    """
    result = await db.execute(
        select(GroupMember).where(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_id,
        ),
    )
    member = result.scalar_one_or_none()
    
    if member is None:
        raise NotGroupMemberError(f'User {user_id} is not a member of group {group_id}')
    
    return member


async def is_group_admin(
    group_id: int,
    user_id: int,
    db: AsyncSession,
) -> GroupMember:
    """
    Check if user is an admin of a group.
    
    Args:
        group_id: Group ID
        user_id: User ID
        db: Database session
        
    Returns:
        GroupMember if user is an admin
        
    Raises:
        NotGroupMemberError: If user is not a member
        NotGroupAdminError: If user is not an admin
    """
    member = await is_group_member(group_id, user_id, db)
    
    if member.role != 'admin':
        raise NotGroupAdminError(f'User {user_id} is not an admin of group {group_id}')
    
    return member

