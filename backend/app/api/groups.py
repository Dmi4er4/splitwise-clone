"""
Groups router.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_user
from app.core.permissions import is_group_admin, is_group_member
from app.database import get_db
from app.models.group import Group, GroupMember
from app.models.user import User
from app.schemas.group import (
    GroupCreate,
    GroupMemberAdd,
    GroupMemberResponse,
    GroupResponse,
    GroupUpdate,
)

router = APIRouter()


@router.get('/', response_model=List[GroupResponse])
async def get_groups(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[GroupResponse]:
    """
    Get all groups where current user is a member.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of groups with member counts
    """
    # Get groups where user is a member
    result = await db.execute(
        select(Group)
        .join(GroupMember)
        .where(GroupMember.user_id == current_user.id)
        .options(selectinload(Group.members).selectinload(GroupMember.user)),
    )
    groups = result.scalars().unique().all()
    
    return [GroupResponse.model_validate(group) for group in groups]


@router.post('/', response_model=GroupResponse, status_code=status.HTTP_201_CREATED)
async def create_group(
    group_data: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GroupResponse:
    """
    Create a new group.
    
    Args:
        group_data: Group creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created group
    """
    # Create group
    group = Group(
        name=group_data.name,
        description=group_data.description,
        created_by=current_user.id,
    )
    db.add(group)
    await db.flush()  # Flush to get group.id
    
    # Add creator as admin member
    member = GroupMember(
        group_id=group.id,
        user_id=current_user.id,
        role='admin',
    )
    db.add(member)
    
    await db.commit()
    await db.refresh(group)
    
    # Load members for response
    await db.refresh(group, ['members'])
    for member in group.members:
        await db.refresh(member, ['user'])
    
    return GroupResponse.model_validate(group)


@router.get('/{group_id}', response_model=GroupResponse)
async def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GroupResponse:
    """
    Get group details.
    
    Args:
        group_id: Group ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Group details
        
    Raises:
        HTTPException: If group not found or user not a member
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Get group with members
    result = await db.execute(
        select(Group)
        .where(Group.id == group_id)
        .options(selectinload(Group.members).selectinload(GroupMember.user)),
    )
    group = result.scalar_one_or_none()
    
    if group is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Group {group_id} not found',
        )
    
    return GroupResponse.model_validate(group)


@router.put('/{group_id}', response_model=GroupResponse)
async def update_group(
    group_id: int,
    group_data: GroupUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GroupResponse:
    """
    Update a group (admin only).
    
    Args:
        group_id: Group ID
        group_data: Group update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated group
        
    Raises:
        HTTPException: If group not found or user not an admin
    """
    # Check admin permission
    await is_group_admin(group_id, current_user.id, db)
    
    # Get group
    result = await db.execute(
        select(Group)
        .where(Group.id == group_id)
        .options(selectinload(Group.members).selectinload(GroupMember.user)),
    )
    group = result.scalar_one_or_none()
    
    if group is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Group {group_id} not found',
        )
    
    # Update group
    if group_data.name is not None:
        group.name = group_data.name
    if group_data.description is not None:
        group.description = group_data.description
    
    await db.commit()
    await db.refresh(group)
    
    # Reload relationships for response
    await db.refresh(group, ['members'])
    for member in group.members:
        await db.refresh(member, ['user'])
    
    return GroupResponse.model_validate(group)


@router.delete('/{group_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a group (admin only).
    
    Args:
        group_id: Group ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If group not found or user not an admin
    """
    # Check admin permission
    await is_group_admin(group_id, current_user.id, db)
    
    # Get group
    result = await db.execute(select(Group).where(Group.id == group_id))
    group = result.scalar_one_or_none()
    
    if group is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Group {group_id} not found',
        )
    
    await db.delete(group)
    await db.commit()


@router.post('/{group_id}/members', response_model=GroupMemberResponse, status_code=status.HTTP_201_CREATED)
async def add_member(
    group_id: int,
    member_data: GroupMemberAdd,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GroupMemberResponse:
    """
    Add a member to a group (admin only).
    
    Args:
        group_id: Group ID
        member_data: Member data (user_id, username, or email)
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated group
        
    Raises:
        HTTPException: If group not found, user not found, or user already a member
    """
    # Check admin permission
    await is_group_admin(group_id, current_user.id, db)
    
    # Find user to add
    user_query = select(User)
    if member_data.user_id is not None:
        user_query = user_query.where(User.id == member_data.user_id)
    elif member_data.username is not None:
        user_query = user_query.where(User.username == member_data.username)
    elif member_data.email is not None:
        user_query = user_query.where(User.email == member_data.email)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Must provide user_id, username, or email',
        )
    
    result = await db.execute(user_query)
    user_to_add = result.scalar_one_or_none()
    
    if user_to_add is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User not found',
        )
    
    # Check if user is already a member
    result = await db.execute(
        select(GroupMember).where(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_to_add.id,
        ),
    )
    if result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='User is already a member of this group',
        )
    
    # Add member
    member = GroupMember(
        group_id=group_id,
        user_id=user_to_add.id,
        role='member',
    )
    db.add(member)
    await db.commit()
    
    # Return the created member
    await db.refresh(member, ['user'])
    return GroupMemberResponse.model_validate(member)


@router.delete('/{group_id}/members/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    group_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Remove a member from a group (admin only).
    
    Args:
        group_id: Group ID
        user_id: User ID to remove
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: If group not found, user not a member, or user not an admin
    """
    # Check admin permission
    await is_group_admin(group_id, current_user.id, db)
    
    # Prevent removing yourself
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Cannot remove yourself from the group',
        )
    
    # Find and remove member
    result = await db.execute(
        select(GroupMember).where(
            GroupMember.group_id == group_id,
            GroupMember.user_id == user_id,
        ),
    )
    member = result.scalar_one_or_none()
    
    if member is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User is not a member of this group',
        )
    
    await db.delete(member)
    await db.commit()
