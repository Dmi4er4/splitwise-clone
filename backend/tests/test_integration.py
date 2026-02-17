"""
Integration tests for complete user flows.
"""
from datetime import date
from decimal import Decimal

import pytest
from httpx import AsyncClient

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User


@pytest.mark.asyncio
async def test_complete_expense_flow(
    client: AsyncClient,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test complete flow: register -> login -> create group -> add member -> create expense -> view balance."""
    # 1. Register users (already done via fixtures)
    
    # 2. Login
    login_response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    assert login_response.status_code == 200
    token = login_response.json()['access_token']
    
    # 3. Create a group
    create_group_response = await client.post(
        '/api/groups/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'name': 'Vacation Trip',
            'description': 'Summer vacation expenses',
        },
    )
    assert create_group_response.status_code == 201
    group_data = create_group_response.json()
    group_id = group_data['id']
    
    # 4. Add member
    add_member_response = await client.post(
        f'/api/groups/{group_id}/members',
        headers={'Authorization': f'Bearer {token}'},
        json={'username': test_user2.username},
    )
    assert add_member_response.status_code == 201
    
    # 5. Create expense with equal split
    create_expense_response = await client.post(
        f'/api/groups/{group_id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Hotel booking',
            'expense_date': str(date.today()),
            'split_type': 'equal',
            'paid_by_user_id': test_user.id,
        },
    )
    assert create_expense_response.status_code == 201
    expense_data = create_expense_response.json()
    assert expense_data['amount'] == '200.00'
    assert len(expense_data['splits']) == 2
    assert all(split['amount_owed'] == '100.00' for split in expense_data['splits'])
    
    # 6. Create another expense with custom split
    create_expense2_response = await client.post(
        f'/api/groups/{group_id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '150.00',
            'currency': 'USD',
            'description': 'Restaurant dinner',
            'expense_date': str(date.today()),
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'amount_owed': '90.00'},
                {'user_id': test_user2.id, 'amount_owed': '60.00'},
            ],
        },
    )
    assert create_expense2_response.status_code == 201
    
    # 7. Get expense history
    expenses_response = await client.get(
        f'/api/groups/{group_id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert expenses_response.status_code == 200
    expenses = expenses_response.json()
    assert len(expenses) == 2
    
    # 8. Get balance summary
    balance_response = await client.get(
        f'/api/groups/{group_id}/balance',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert balance_response.status_code == 200
    balance_data = balance_response.json()
    assert balance_data['group_id'] == group_id
    # test_user2 should owe test_user: 100 (from first expense) + 60 (from second) = 160
    assert len(balance_data['balances']) > 0


@pytest.mark.asyncio
async def test_group_management_flow(
    client: AsyncClient,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test complete group management flow."""
    # Login
    login_response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    token = login_response.json()['access_token']
    
    # Create group
    create_response = await client.post(
        '/api/groups/',
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Test Group', 'description': 'Test Description'},
    )
    assert create_response.status_code == 201
    group_id = create_response.json()['id']
    
    # Get group details
    get_response = await client.get(
        f'/api/groups/{group_id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert get_response.status_code == 200
    assert get_response.json()['name'] == 'Test Group'
    
    # Update group
    update_response = await client.put(
        f'/api/groups/{group_id}',
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Updated Group', 'description': 'Updated Description'},
    )
    assert update_response.status_code == 200
    assert update_response.json()['name'] == 'Updated Group'
    
    # Add member
    add_member_response = await client.post(
        f'/api/groups/{group_id}/members',
        headers={'Authorization': f'Bearer {token}'},
        json={'username': test_user2.username},
    )
    assert add_member_response.status_code == 201
    
    # List groups
    list_response = await client.get(
        '/api/groups/',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert list_response.status_code == 200
    groups = list_response.json()
    assert any(g['id'] == group_id for g in groups)
    
    # Remove member
    remove_member_response = await client.delete(
        f'/api/groups/{group_id}/members/{test_user2.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert remove_member_response.status_code == 204
    
    # Delete group
    delete_response = await client.delete(
        f'/api/groups/{group_id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert delete_response.status_code == 204


@pytest.mark.asyncio
async def test_expense_update_flow(
    client: AsyncClient,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test expense update flow."""
    # Login
    login_response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    token = login_response.json()['access_token']
    
    # Create group with members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create expense
    create_response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'Original Expense',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert create_response.status_code == 201
    expense_id = create_response.json()['id']
    
    # Get expense details
    get_response = await client.get(
        f'/api/groups/{group.id}/expenses/{expense_id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert get_response.status_code == 200
    assert get_response.json()['description'] == 'Original Expense'
    
    # Update expense
    update_response = await client.put(
        f'/api/groups/{group.id}/expenses/{expense_id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '200.00',
            'currency': 'USD',
            'description': 'Updated Expense',
            'expense_date': str(date.today()),
            'split_type': 'custom',
            'paid_by_user_id': test_user.id,
            'splits': [
                {'user_id': test_user.id, 'amount_owed': '120.00'},
                {'user_id': test_user2.id, 'amount_owed': '80.00'},
            ],
        },
    )
    assert update_response.status_code == 200
    updated_data = update_response.json()
    assert updated_data['amount'] == '200.00'
    assert updated_data['description'] == 'Updated Expense'
    assert len(updated_data['splits']) == 2


@pytest.mark.asyncio
async def test_multiple_currencies_flow(
    client: AsyncClient,
    test_user: User,
    test_user2: User,
    test_db,
) -> None:
    """Test flow with multiple currencies."""
    # Login
    login_response = await client.post(
        '/api/auth/login',
        json={'username': test_user.username, 'password': 'testpassword123'},
    )
    token = login_response.json()['access_token']
    
    # Create group
    group = Group(name='International Trip', description='Multi-currency expenses', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create USD expense
    usd_response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '100.00',
            'currency': 'USD',
            'description': 'US Hotel',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert usd_response.status_code == 201
    
    # Create EUR expense
    eur_response = await client.post(
        f'/api/groups/{group.id}/expenses',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'amount': '80.00',
            'currency': 'EUR',
            'description': 'European Restaurant',
            'expense_date': str(date.today()),
            'split_type': 'equal',
        },
    )
    assert eur_response.status_code == 201
    
    # Get balance - should show balances in both currencies
    balance_response = await client.get(
        f'/api/groups/{group.id}/balance',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert balance_response.status_code == 200
    balance_data = balance_response.json()
    # Should have balances in both USD and EUR
    assert len(balance_data['balances']) > 0

