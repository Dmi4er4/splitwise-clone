"""
Additional tests for expense endpoints to increase coverage.
"""
from datetime import date
from decimal import Decimal

import pytest
from httpx import AsyncClient

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_create_expense_paid_by_different_user(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense where paid_by_user_id is different from current user."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user2.id,  # Different from current user
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data['paid_by_user_id'] == test_user2.id


@pytest.mark.asyncio
async def test_create_expense_paid_by_non_member(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense where paid_by_user_id is not a member of the group."""
    # Create a group with only test_user
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user2.id,  # Not a member
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_expenses_pagination_edge_cases(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test expense pagination with edge cases."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    # Test with page=1, limit=1
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=1&limit=1',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    
    # Test with large limit
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=1&limit=100',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    
    # Test with invalid page (should default to 1)
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=0&limit=20',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    # Should either return 422 or default to page 1
    assert response.status_code in [200, 422]


@pytest.mark.asyncio
async def test_update_expense_paid_by_different_user(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test updating an expense with paid_by_user_id different from original."""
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
        description='Original Expense',
        expense_date=date.today(),
    )
    test_db.add(expense)
    await test_db.flush()
    
    split = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user.id,
        amount_owed=Decimal('50.00'),
    )
    split2 = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user2.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split)
    test_db.add(split2)
    await test_db.commit()
    
    # Update expense with different paid_by_user_id
    response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user2.id,  # Different payer
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['paid_by_user_id'] == test_user2.id


@pytest.mark.asyncio
async def test_update_expense_paid_by_non_member(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test updating an expense with paid_by_user_id not in group."""
    # Create a group with only test_user
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Original Expense',
        expense_date=date.today(),
    )
    test_db.add(expense)
    await test_db.flush()
    
    split = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user.id,
        amount_owed=Decimal('100.00'),
    )
    test_db.add(split)
    await test_db.commit()
    
    # Try to update with paid_by_user_id not in group
    response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user2.id,  # Not a member
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_update_expense_without_paid_by_user_id(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test updating an expense without providing paid_by_user_id (should keep original)."""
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
        description='Original Expense',
        expense_date=date.today(),
    )
    test_db.add(expense)
    await test_db.flush()
    
    split = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user.id,
        amount_owed=Decimal('50.00'),
    )
    split2 = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user2.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split)
    test_db.add(split2)
    await test_db.commit()
    
    # Update expense without paid_by_user_id
    response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            # No paid_by_user_id - should keep original
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['paid_by_user_id'] == test_user.id  # Should remain unchanged

