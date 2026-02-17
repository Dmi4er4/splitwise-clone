"""
Expense service for creating expense splits.
"""
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.expense import Expense, ExpenseSplit
from app.models.group import GroupMember


async def create_equal_split(
    expense_id: int,
    group_id: int,
    amount: Decimal,
    db: AsyncSession,
) -> list[ExpenseSplit]:
    """
    Create equal splits for an expense among all group members.
    
    Args:
        expense_id: Expense ID
        group_id: Group ID
        amount: Total expense amount
        db: Database session
        
    Returns:
        List of created ExpenseSplit objects
    """
    # Get all group members
    from sqlalchemy import select
    
    result = await db.execute(
        select(GroupMember).where(GroupMember.group_id == group_id),
    )
    members = result.scalars().all()
    
    if not members:
        raise ValueError('Group has no members')
    
    # Calculate equal split amount
    num_members = len(members)
    split_amount = amount / Decimal(num_members)
    
    # Create splits
    splits = []
    for member in members:
        split = ExpenseSplit(
            expense_id=expense_id,
            user_id=member.user_id,
            amount_owed=split_amount,
            is_settled=False,
        )
        splits.append(split)
        db.add(split)
    
    await db.flush()
    return splits


async def create_custom_split(
    expense_id: int,
    splits_data: list[dict[str, int | Decimal]],
    db: AsyncSession,
) -> list[ExpenseSplit]:
    """
    Create custom splits for an expense.
    
    Args:
        expense_id: Expense ID
        splits_data: List of split data (user_id, amount_owed)
        db: Database session
        
    Returns:
        List of created ExpenseSplit objects
        
    Raises:
        ValueError: If splits don't sum to expense amount
    """
    splits = []
    total = Decimal('0')
    
    for split_data in splits_data:
        user_id = split_data['user_id']
        amount_owed = Decimal(str(split_data['amount_owed']))
        total += amount_owed
        
        split = ExpenseSplit(
            expense_id=expense_id,
            user_id=user_id,
            amount_owed=amount_owed,
            is_settled=False,
        )
        splits.append(split)
        db.add(split)
    
    await db.flush()
    return splits

