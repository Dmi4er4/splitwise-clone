"""
Balance calculation service.
"""
from collections import defaultdict
from decimal import Decimal
from typing import Dict

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense, ExpenseSplit
from app.models.user import User


def optimize_balances(
    balances: Dict[int, Dict[int, Decimal]],
) -> Dict[int, Dict[int, Decimal]]:
    """
    Optimize balances by netting out mutual debts.
    
    If A owes B 10 and B owes A 5, the result is A owes B 5.
    This minimizes the number of transactions needed.
    
    Args:
        balances: Dict of {debtor_id: {creditor_id: amount}}
        
    Returns:
        Optimized balances with mutual debts netted out
    """
    optimized: Dict[int, Dict[int, Decimal]] = defaultdict(lambda: defaultdict(Decimal))
    
    # First, collect all debts
    for debtor_id, creditors in balances.items():
        for creditor_id, amount in creditors.items():
            if amount > Decimal('0.01'):  # Only process significant amounts
                optimized[debtor_id][creditor_id] = amount
    
    # Net out mutual debts
    # If A owes B X and B owes A Y, keep only the difference
    users = set(optimized.keys())
    for creditor_id, creditors in list(optimized.items()):
        users.update(creditors.keys())
    
    # Process each pair of users
    users_list = list(users)
    for i, user_a in enumerate(users_list):
        for user_b in users_list[i + 1:]:
            debt_ab = optimized[user_a].get(user_b, Decimal('0'))
            debt_ba = optimized[user_b].get(user_a, Decimal('0'))
            
            if debt_ab > Decimal('0') and debt_ba > Decimal('0'):
                # Both owe each other - net them out
                if debt_ab > debt_ba:
                    # A owes more to B than B owes to A
                    net_amount = debt_ab - debt_ba
                    if net_amount > Decimal('0.01'):
                        optimized[user_a][user_b] = net_amount
                    optimized[user_b].pop(user_a, None)
                elif debt_ba > debt_ab:
                    # B owes more to A than A owes to B
                    net_amount = debt_ba - debt_ab
                    if net_amount > Decimal('0.01'):
                        optimized[user_b][user_a] = net_amount
                    optimized[user_a].pop(user_b, None)
                else:
                    # Equal amounts - cancel out
                    optimized[user_a].pop(user_b, None)
                    optimized[user_b].pop(user_a, None)
    
    # Remove empty entries
    result = {
        debtor_id: dict(creditors)
        for debtor_id, creditors in optimized.items()
        if creditors
    }
    
    return result


async def calculate_group_balance(
    group_id: int,
    db: AsyncSession,
) -> Dict[int, Dict[str, Dict[int, Decimal]]]:
    """
    Calculate net balances for all members of a group, grouped by currency.
    
    For each user, calculates:
    - Total amount they owe (from ExpenseSplits) per currency
    - Net balance: what they owe minus what they paid, grouped by currency
    
    Returns a nested dict: {user_id: {currency: {owed_to_user_id: amount}}}
    Where net_amount is positive if user owes money.
    
    Args:
        group_id: Group ID
        db: Database session
        
    Returns:
        Nested dict of balances grouped by currency: {user_id: {currency: {owed_to_user_id: amount}}}
    """
    # Get all expenses for the group
    expenses_result = await db.execute(
        select(Expense).where(Expense.group_id == group_id),
    )
    expenses = expenses_result.scalars().all()
    
    # Initialize balance tracking: {user_id: {currency: {owed_to_user_id: amount}}}
    balances: Dict[int, Dict[str, Dict[int, Decimal]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(Decimal))
    )
    
    # Process each expense
    for expense in expenses:
        payer_id = expense.paid_by_user_id
        currency = expense.currency
        
        # Get all splits for this expense
        splits_result = await db.execute(
            select(ExpenseSplit).where(ExpenseSplit.expense_id == expense.id),
        )
        splits = splits_result.scalars().all()
        
        # Track who owes what to the payer (grouped by currency)
        for split in splits:
            debtor_id = split.user_id
            amount_owed = split.amount_owed
            
            # If debtor is not the payer, they owe the payer
            if debtor_id != payer_id:
                balances[debtor_id][currency][payer_id] += amount_owed
    
    # Group balances by currency for optimization
    # Structure: {currency: {debtor_id: {creditor_id: amount}}}
    balances_by_currency: Dict[str, Dict[int, Dict[int, Decimal]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(Decimal))
    )
    
    for user_id, currencies in balances.items():
        for currency, owed_to in currencies.items():
            for creditor_id, amount in owed_to.items():
                balances_by_currency[currency][user_id][creditor_id] = amount
    
    # Optimize balances for each currency
    optimized_result: Dict[int, Dict[str, Dict[int, Decimal]]] = defaultdict(
        lambda: defaultdict(dict)
    )
    
    for currency, currency_balances in balances_by_currency.items():
        # Optimize all balances for this currency together
        optimized = optimize_balances(currency_balances)
        
        # Reorganize back to {user_id: {currency: {creditor_id: amount}}}
        for debtor_id, creditors in optimized.items():
            optimized_result[debtor_id][currency] = creditors
    
    # Convert defaultdict to regular dict and remove empty entries
    result = {
        user_id: {currency: dict(creditors) for currency, creditors in currencies.items()}
        for user_id, currencies in optimized_result.items()
        if currencies
    }
    
    return result

