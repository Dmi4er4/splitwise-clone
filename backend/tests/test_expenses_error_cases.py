"""
Tests for expense endpoint error cases to increase coverage.
"""
from datetime import date
from decimal import Decimal

import pytest
from httpx import AsyncClient

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_create_expense_split_missing_both_fields(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating expense with split missing both amount_owed and percentage."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # This should fail at Pydantic validation level (422)
    # But if it passes validation, should fail at business logic level (400)
    response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id},  # Missing both fields
            ],
        },
    )
    # Should fail validation
    assert response.status_code in [400, 422]


@pytest.mark.asyncio
async def test_create_expense_mixed_percentage_and_amount(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating expense with mixed percentage and amount splits."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Mix percentage and amount - should use percentage validation
    response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'percentage': '60.00'},
                {'user_id': test_user2.id, 'amount_owed': '40.00'},
            ],
        },
    )
    # Should validate percentages sum to 100
    assert response.status_code in [400, 422]


@pytest.mark.asyncio
async def test_get_expenses_empty_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting expenses for a group with no expenses."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    response = await client.get(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data == []  # Empty list


@pytest.mark.asyncio
async def test_get_expenses_different_pages(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting expenses with different page numbers."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    # Create 3 expenses
    for i in range(3):
        expense = Expense(
            group_id=group.id,
            paid_by_user_id=test_user.id,
            amount=Decimal('100.00'),
            currency='USD',
            description=f'Expense {i}',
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
    
    # Get first page
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=1&limit=2',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    assert len(response.json()) == 2
    
    # Get second page
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=2&limit=2',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    assert len(response.json()) == 1
    
    # Get third page (should be empty)
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=3&limit=2',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    assert len(response.json()) == 0

