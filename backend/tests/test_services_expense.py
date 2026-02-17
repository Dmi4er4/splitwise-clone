"""
Tests for expense service functions.
"""
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User
from app.services.expense import create_custom_split, create_equal_split


@pytest.mark.asyncio
async def test_create_equal_split(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test creating equal splits for an expense."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense)
    await test_db.flush()
    
    # Create equal splits
    splits = await create_equal_split(expense.id, group.id, Decimal('100.00'), test_db)
    
    assert len(splits) == 2
    assert all(split.amount_owed == Decimal('50.00') for split in splits)
    assert all(split.expense_id == expense.id for split in splits)
    assert all(not split.is_settled for split in splits)
    
    # Verify splits are in database
    from sqlalchemy import select
    result = await test_db.execute(
        select(ExpenseSplit).where(ExpenseSplit.expense_id == expense.id),
    )
    db_splits = result.scalars().all()
    assert len(db_splits) == 2


@pytest.mark.asyncio
async def test_create_equal_split_three_members(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test creating equal splits for three members."""
    # Create a third user
    user3 = User(
        username='testuser3',
        email='test3@example.com',
        hashed_password='hashed',
        full_name='Test User 3',
    )
    test_db.add(user3)
    await test_db.flush()
    
    # Create a group with three members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    member3 = GroupMember(group_id=group.id, user_id=user3.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    test_db.add(member3)
    await test_db.commit()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('99.99'),
        currency='USD',
        description='Test Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense)
    await test_db.flush()
    
    # Create equal splits
    splits = await create_equal_split(expense.id, group.id, Decimal('99.99'), test_db)
    
    assert len(splits) == 3
    # Each should owe approximately 33.33
    assert all(split.amount_owed == Decimal('33.33') for split in splits)


@pytest.mark.asyncio
async def test_create_equal_split_no_members(
    test_db: AsyncSession,
    test_user: User,
) -> None:
    """Test creating equal splits when group has no members."""
    # Create a group with no members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense)
    await test_db.flush()
    
    # Try to create equal splits - should raise ValueError
    with pytest.raises(ValueError, match='Group has no members'):
        await create_equal_split(expense.id, group.id, Decimal('100.00'), test_db)


@pytest.mark.asyncio
async def test_create_custom_split(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test creating custom splits for an expense."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense)
    await test_db.flush()
    
    # Create custom splits
    splits_data = [
        {'user_id': test_user.id, 'amount_owed': Decimal('60.00')},
        {'user_id': test_user2.id, 'amount_owed': Decimal('40.00')},
    ]
    
    splits = await create_custom_split(expense.id, splits_data, test_db)
    
    assert len(splits) == 2
    assert splits[0].amount_owed == Decimal('60.00')
    assert splits[1].amount_owed == Decimal('40.00')
    assert all(split.expense_id == expense.id for split in splits)
    assert all(not split.is_settled for split in splits)


@pytest.mark.asyncio
async def test_create_custom_split_single_user(
    test_db: AsyncSession,
    test_user: User,
) -> None:
    """Test creating custom split for a single user."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('50.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense)
    await test_db.flush()
    
    # Create custom split
    splits_data = [
        {'user_id': test_user.id, 'amount_owed': Decimal('50.00')},
    ]
    
    splits = await create_custom_split(expense.id, splits_data, test_db)
    
    assert len(splits) == 1
    assert splits[0].amount_owed == Decimal('50.00')
    assert splits[0].user_id == test_user.id

