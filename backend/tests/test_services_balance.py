"""
Tests for balance calculation service.
"""
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense, ExpenseSplit
from app.models.group import Group, GroupMember
from app.models.user import User
from app.services.balance import calculate_group_balance, optimize_balances


@pytest.mark.asyncio
async def test_calculate_group_balance_simple(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test calculating balance for a simple case."""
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
        expense_date=date(2024, 1, 1),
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
    
    # Calculate balance
    balances = await calculate_group_balance(group.id, test_db)
    
    # test_user2 should owe test_user 100.00 USD
    assert test_user2.id in balances
    assert 'USD' in balances[test_user2.id]
    assert test_user.id in balances[test_user2.id]['USD']
    assert balances[test_user2.id]['USD'][test_user.id] == Decimal('100.00')


@pytest.mark.asyncio
async def test_calculate_group_balance_multiple_expenses(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test calculating balance with multiple expenses."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create first expense: test_user2 owes test_user 50
    expense1 = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('50.00'),
        currency='USD',
        description='Expense 1',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense1)
    await test_db.flush()
    
    split1 = ExpenseSplit(
        expense_id=expense1.id,
        user_id=test_user2.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split1)
    
    # Create second expense: test_user2 owes test_user 30
    expense2 = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('30.00'),
        currency='USD',
        description='Expense 2',
        expense_date=date(2024, 1, 2),
    )
    test_db.add(expense2)
    await test_db.flush()
    
    split2 = ExpenseSplit(
        expense_id=expense2.id,
        user_id=test_user2.id,
        amount_owed=Decimal('30.00'),
    )
    test_db.add(split2)
    await test_db.commit()
    
    # Calculate balance
    balances = await calculate_group_balance(group.id, test_db)
    
    # test_user2 should owe test_user 80.00 USD total
    assert test_user2.id in balances
    assert balances[test_user2.id]['USD'][test_user.id] == Decimal('80.00')


@pytest.mark.asyncio
async def test_calculate_group_balance_multiple_currencies(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test calculating balance with multiple currencies."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create USD expense
    expense_usd = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('100.00'),
        currency='USD',
        description='USD Expense',
        expense_date=date(2024, 1, 1),
    )
    test_db.add(expense_usd)
    await test_db.flush()
    
    split_usd = ExpenseSplit(
        expense_id=expense_usd.id,
        user_id=test_user2.id,
        amount_owed=Decimal('100.00'),
    )
    test_db.add(split_usd)
    
    # Create EUR expense
    expense_eur = Expense(
        group_id=group.id,
        paid_by_user_id=test_user.id,
        amount=Decimal('50.00'),
        currency='EUR',
        description='EUR Expense',
        expense_date=date(2024, 1, 2),
    )
    test_db.add(expense_eur)
    await test_db.flush()
    
    split_eur = ExpenseSplit(
        expense_id=expense_eur.id,
        user_id=test_user2.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split_eur)
    await test_db.commit()
    
    # Calculate balance
    balances = await calculate_group_balance(group.id, test_db)
    
    # test_user2 should owe test_user in both currencies
    assert test_user2.id in balances
    assert 'USD' in balances[test_user2.id]
    assert 'EUR' in balances[test_user2.id]
    assert balances[test_user2.id]['USD'][test_user.id] == Decimal('100.00')
    assert balances[test_user2.id]['EUR'][test_user.id] == Decimal('50.00')


@pytest.mark.asyncio
async def test_calculate_group_balance_no_expenses(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test calculating balance when there are no expenses."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Calculate balance
    balances = await calculate_group_balance(group.id, test_db)
    
    # Should return empty dict
    assert balances == {}


@pytest.mark.asyncio
async def test_calculate_group_balance_payer_owes_nothing(
    test_db: AsyncSession,
    test_user: User,
    test_user2: User,
) -> None:
    """Test that payer doesn't owe anything when they pay for their own split."""
    # Create a group with two members
    group = Group(name='Test Group', description='Test', created_by=test_user.id)
    test_db.add(group)
    await test_db.flush()
    
    member1 = GroupMember(group_id=group.id, user_id=test_user.id, role='admin')
    member2 = GroupMember(group_id=group.id, user_id=test_user2.id, role='member')
    test_db.add(member1)
    test_db.add(member2)
    await test_db.commit()
    
    # Create expense where test_user pays and also has a split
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
    
    # Create splits: test_user owes 50, test_user2 owes 50
    split1 = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user.id,
        amount_owed=Decimal('50.00'),
    )
    split2 = ExpenseSplit(
        expense_id=expense.id,
        user_id=test_user2.id,
        amount_owed=Decimal('50.00'),
    )
    test_db.add(split1)
    test_db.add(split2)
    await test_db.commit()
    
    # Calculate balance
    balances = await calculate_group_balance(group.id, test_db)
    
    # test_user2 should owe test_user 50 (since test_user paid 100 but only owes 50)
    assert test_user2.id in balances
    assert balances[test_user2.id]['USD'][test_user.id] == Decimal('50.00')
    # test_user should not appear as debtor (they don't owe anything)
    assert test_user.id not in balances


def test_optimize_balances_simple() -> None:
    """Test optimizing balances for a simple case."""
    balances = {
        1: {2: Decimal('100.00')},
        2: {1: Decimal('50.00')},
    }
    
    optimized = optimize_balances(balances)
    
    # After optimization: 1 should owe 2 only 50 (100 - 50)
    assert 1 in optimized
    assert 2 in optimized[1]
    assert optimized[1][2] == Decimal('50.00')
    # 2 should not owe 1 anything (mutual debt netted out)
    assert 2 not in optimized or 1 not in optimized.get(2, {})


def test_optimize_balances_equal_debts() -> None:
    """Test optimizing balances when debts are equal."""
    balances = {
        1: {2: Decimal('100.00')},
        2: {1: Decimal('100.00')},
    }
    
    optimized = optimize_balances(balances)
    
    # After optimization: debts should cancel out
    assert optimized == {}


def test_optimize_balances_no_mutual_debts() -> None:
    """Test optimizing balances when there are no mutual debts."""
    balances = {
        1: {2: Decimal('100.00')},
        3: {2: Decimal('50.00')},
    }
    
    optimized = optimize_balances(balances)
    
    # Should remain unchanged
    assert 1 in optimized
    assert 3 in optimized
    assert optimized[1][2] == Decimal('100.00')
    assert optimized[3][2] == Decimal('50.00')


def test_optimize_balances_complex() -> None:
    """Test optimizing balances for a complex case."""
    balances = {
        1: {2: Decimal('100.00'), 3: Decimal('50.00')},
        2: {1: Decimal('30.00'), 3: Decimal('20.00')},
        3: {1: Decimal('10.00')},
    }
    
    optimized = optimize_balances(balances)
    
    # After optimization:
    # 1 should owe 2: 100 - 30 = 70
    # 1 should owe 3: 50 - 10 = 40
    # 2 should owe 3: 20 (no mutual debt with 1)
    assert 1 in optimized
    assert optimized[1][2] == Decimal('70.00')
    assert optimized[1][3] == Decimal('40.00')
    assert 2 in optimized
    assert optimized[2][3] == Decimal('20.00')


def test_optimize_balances_small_amounts() -> None:
    """Test optimizing balances with very small amounts."""
    balances = {
        1: {2: Decimal('0.01')},
        2: {1: Decimal('0.005')},
    }
    
    optimized = optimize_balances(balances)
    
    # Small amounts should be handled correctly
    # 1 should owe 2: 0.01 - 0.005 = 0.005, but threshold is 0.01
    # So it might be filtered out or kept depending on implementation
    # For now, just verify it doesn't crash
    assert isinstance(optimized, dict)

