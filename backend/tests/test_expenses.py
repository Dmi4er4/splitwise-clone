"""
Tests for expense management endpoints.
"""
from datetime import date, timedelta
from decimal import Decimal

import pytest
from httpx import AsyncClient

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_create_expense_equal_split(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with equal split."""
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
            'paid_by_user_id': test_user.id,
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data['amount'] == '100.00'
    assert data['description'] == 'Test Expense'
    assert len(data['splits']) == 2
    # Each member should owe 50.00
    assert all(split['amount_owed'] == '50.00' for split in data['splits'])


@pytest.mark.asyncio
async def test_create_expense_custom_split(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with custom split."""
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
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'amount_owed': '60.00'},
                {'user_id': test_user2.id, 'amount_owed': '40.00'},
            ],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data['amount'] == '100.00'
    assert len(data['splits']) == 2
    # Check split amounts
    split_amounts = {split['user_id']: split['amount_owed'] for split in data['splits']}
    assert split_amounts[test_user.id] == '60.00'
    assert split_amounts[test_user2.id] == '40.00'


@pytest.mark.asyncio
async def test_create_expense_percentage_split(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with percentage split."""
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
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'percentage': '60.00'},
                {'user_id': test_user2.id, 'percentage': '40.00'},
            ],
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data['amount'] == '100.00'
    assert len(data['splits']) == 2
    # Check split amounts (60% and 40% of 100)
    split_amounts = {split['user_id']: split['amount_owed'] for split in data['splits']}
    assert split_amounts[test_user.id] == '60.00'
    assert split_amounts[test_user2.id] == '40.00'


@pytest.mark.asyncio
async def test_create_expense_invalid_split_sum(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with invalid split sum."""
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
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'amount_owed': '50.00'},
                {'user_id': test_user2.id, 'amount_owed': '40.00'},  # Sum is 90, not 100
            ],
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_expenses(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting expense history."""
    # Create a group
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
        description='Test Expense',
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
    
    response = await client.get(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any(e['description'] == 'Test Expense' for e in data)


@pytest.mark.asyncio
async def test_get_balance(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test getting balance summary."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create an expense where test_user2 owes test_user
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date.today(),
    )
    test_db.add(expense)
    await test_db.flush()
    
    split = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user2.id,
        amount_owed=Decimal('100.00'),
    )
    test_db.add(split)
    await test_db.commit()
    
    response = await client.get(
        f'/api/groups/{group.id}/balance',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['group_id'] == group.id
    # test_user2 should owe test_user
    balances = data['balances']
    assert len(balances) > 0


@pytest.mark.asyncio
async def test_update_expense(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test updating an expense."""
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
    
    # Update the expense
    response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user.id,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data['amount'] == '200.00'
    assert data['description'] == 'Updated Expense'
    assert len(data['splits']) == 2
    # Each member should owe 100.00 now
    assert all(split['amount_owed'] == '100.00' for split in data['splits'])


@pytest.mark.asyncio
async def test_create_expense_zero_amount(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test creating an expense with zero amount."""
    # Create a group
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
            'amount': '0.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert response.status_code == 422  # Pydantic validation error


@pytest.mark.asyncio
async def test_create_expense_negative_amount(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test creating an expense with negative amount."""
    # Create a group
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
            'amount': '-100.00',
            'currency': 'USD',
            'description': 'Test Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert response.status_code == 422  # Pydantic validation error


@pytest.mark.asyncio
async def test_create_expense_custom_no_splits(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test creating an expense with custom split type but no splits."""
    # Create a group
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
            'split_type': 'custom',
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_expense_invalid_percentage_sum(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with percentages that don't sum to 100."""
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
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'percentage': '50.00'},
                {'user_id': test_user2.id, 'percentage': '40.00'},  # Sum is 90, not 100
            ],
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_create_expense_user_not_in_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with paid_by_user_id not in group."""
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
            'paid_by_user_id': test_user2.id,  # test_user2 is not in group
        },
    )
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_expense_not_found(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting a non-existent expense."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    response = await client.get(
        f'/api/groups/{group.id}/expenses/99999',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_expenses_pagination(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting expenses with pagination."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    # Create multiple expenses
    for i in range(5):
        expense = Expense(
            group_id=group.id,
            paid_by_user_id=test_user.id,
            amount=Decimal('100.00'),
            currency='USD',
            description=f'Test Expense {i}',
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
    data = response.json()
    assert len(data) == 2
    
    # Get second page
    response = await client.get(
        f'/api/groups/{group.id}/expenses?page=2&limit=2',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


@pytest.mark.asyncio
async def test_create_expense_split_missing_amount_and_percentage(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense with split missing both amount and percentage."""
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
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id},  # Missing both amount_owed and percentage
            ],
        },
    )
    assert response.status_code == 422  # Pydantic validation error


@pytest.mark.asyncio
async def test_create_expense_without_paid_by_user_id(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test creating an expense without paid_by_user_id (should use current user)."""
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
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data['paid_by_user_id'] == test_user.id  # Should default to current user


@pytest.mark.asyncio
async def test_get_expense_details(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting expense details."""
    # Create a group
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
        description='Test Expense',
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
    
    response = await client.get(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['id'] == expense.id
    assert data['amount'] == '100.00'
    assert data['description'] == 'Test Expense'


@pytest.mark.asyncio
async def test_get_expense_not_in_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test getting expense from a group user is not a member of."""
    # Create a group with test_user2
    group = Group(name='Test Group', description='Test', created_by=test_user2.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user2.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    # Create an expense
    expense = Expense(
        group_id=group.id,
        paid_by_user_id=test_user2.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Test Expense',
        expense_date=date.today(),
    )
    test_db.add(expense)
    await test_db.commit()
    
    # Try to access expense with test_user (not a member)
    response = await client.get(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 403  # Forbidden - not a member


@pytest.mark.asyncio
async def test_update_expense_not_found(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test updating a non-existent expense."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    response = await client.put(
        f'/api/groups/{group.id}/expenses/99999',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_expense_zero_amount(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test updating an expense with zero amount."""
    # Create a group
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
        description='Test Expense',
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
    
    response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense.id}',
        headers={'Authorization': f'Bearer {auth_token}'},
        json={
            'amount': '0.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user.id,
        },
    )
    # Should fail validation - amount must be > 0 (Pydantic validation)
    assert response.status_code in [400, 422]  # Could be either validation or business logic error


@pytest.mark.asyncio
async def test_get_balance_empty_group(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_db,
) -> None:
    """Test getting balance for a group with no expenses."""
    # Create a group
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    test_db.add(member)
    await test_db.commit()
    
    response = await client.get(
        f'/api/groups/{group.id}/balance',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['group_id'] == group.id
    assert data['balances'] == []  # No balances when no expenses


@pytest.mark.asyncio
async def test_get_balance_complex_scenario(
    client: AsyncClient,
    auth_token: str,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test getting balance for a complex scenario with multiple expenses."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create multiple expenses
    # Expense 1: test_user pays 100, test_user2 owes 100
    expense1 = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='Expense 1',
        expense_date=date.today(),
    )
    test_db.add(expense1)
    await test_db.flush()
    
    split1 = ExpenseSplit(
        expense_id=expense1.id,
        user_id=test_user2.id,
        amount_owed=Decimal('100.00'),
    )
    test_db.add(split1)
    
    # Expense 2: test_user2 pays 50, test_user owes 50
    expense2 = Expense(
        group_id=group.id,
        paid_by_user_id=test_user2.id,
        amount=Decimal('50.00'),
        currency='USD',
        description='Expense 2',
        expense_date=date.today(),
    )
    test_db.add(expense2)
    await test_db.flush()
    
    split2 = ExpenseSplit(
        expense_id=expense2.id,
        user_id=test_user.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split2)
    await test_db.commit()
    
    # Get balance
    response = await client.get(
        f'/api/groups/{group.id}/balance',
        headers={'Authorization': f'Bearer {auth_token}'},
    )
    assert response.status_code == 200
    data = response.json()
    assert data['group_id'] == group.id
    # After optimization: test_user2 should owe test_user 50 (100 - 50)
    assert len(data['balances']) > 0

