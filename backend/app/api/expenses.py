"""
Expenses router.
"""
from decimal import Decimal
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.auth import get_current_user
from app.core.permissions import is_group_member
from app.database import get_db
from app.models.expense import Expense, ExpenseSplit
from app.models.group import GroupMember
from app.models.user import User
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSplitCreate,
    ExpenseUpdate,
    GroupBalanceResponse,
)
from app.services.balance import calculate_group_balance
from app.services.expense import create_custom_split, create_equal_split

router = APIRouter()


@router.post(
    '/{group_id}/expenses',
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_expense(
    group_id: int,
    expense_data: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ExpenseResponse:
    """
    Create an expense for a group.
    
    Args:
        group_id: Group ID
        expense_data: Expense creation data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Created expense with splits
        
    Raises:
        HTTPException: If group not found, user not a member, or validation fails
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Amount validation is handled by Pydantic schema (Field(..., gt=0))
    
    # Determine who paid for the expense
    paid_by_user_id = expense_data.paid_by_user_id or current_user.id
    
    # Validate that paid_by_user_id is a member of the group
    if paid_by_user_id != current_user.id:
        result = await db.execute(
            select(GroupMember).where(
                GroupMember.group_id == group_id,
                GroupMember.user_id == paid_by_user_id,
            ),
        )
        if result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'User {paid_by_user_id} is not a member of this group',
            )
    
    # Create expense
    expense = Expense(
        group_id=group_id,
        paid_by_user_id=paid_by_user_id,
        amount=expense_data.amount,
        currency=expense_data.currency,
        description=expense_data.description,
        expense_date=expense_data.expense_date,
    )
    db.add(expense)
    await db.flush()  # Flush to get expense.id
    
    # Create splits
    if expense_data.split_type == 'equal':
        await create_equal_split(expense.id, group_id, expense_data.amount, db)
    elif expense_data.split_type == 'custom':
        if not expense_data.splits:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Custom splits must be provided for custom split type',
            )
        
        # Process splits: convert percentages to amounts if needed
        splits_data: list[dict[str, int | Decimal]] = []
        total_splits = Decimal('0')
        total_percentage = Decimal('0')
        
        for split in expense_data.splits:
            if split.percentage is not None:
                # Calculate amount from percentage
                amount_owed = (expense_data.amount * split.percentage) / Decimal('100')
                total_percentage += split.percentage
                splits_data.append({'user_id': split.user_id, 'amount_owed': amount_owed})
                total_splits += amount_owed
            elif split.amount_owed is not None:
                splits_data.append({'user_id': split.user_id, 'amount_owed': split.amount_owed})
                total_splits += split.amount_owed
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Split for user {split.user_id} must have either amount_owed or percentage',
                )
        
        # Validate: if using percentages, they should sum to 100; if using amounts, they should sum to expense amount
        if any(split.percentage is not None for split in expense_data.splits):
            # Using percentages
            if abs(total_percentage - Decimal('100')) > Decimal('0.01'):  # Allow small rounding differences
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Percentages sum ({total_percentage}) must equal 100%',
                )
        else:
            # Using amounts
            if abs(total_splits - expense_data.amount) > Decimal('0.01'):  # Allow small rounding differences
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Splits sum ({total_splits}) must equal expense amount ({expense_data.amount})',
                )
        
        await create_custom_split(expense.id, splits_data, db)
    
    await db.commit()
    await db.refresh(expense)
    
    # Load relationships for response
    await db.refresh(expense, ['paid_by_user', 'splits'])
    from app.models.expense import ExpenseSplit as ExpenseSplitModel
    for split_item in expense.splits:
        if isinstance(split_item, ExpenseSplitModel):
            await db.refresh(split_item, ['user'])
    
    return ExpenseResponse.model_validate(expense)


@router.get('/{group_id}/expenses', response_model=List[ExpenseResponse])
async def get_expenses(
    group_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[ExpenseResponse]:
    """
    Get expense history for a group with pagination.
    
    Args:
        group_id: Group ID
        page: Page number (1-indexed)
        limit: Items per page
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        List of expenses with splits
        
    Raises:
        HTTPException: If group not found or user not a member
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Calculate offset
    offset = (page - 1) * limit
    
    # Get expenses with pagination
    result = await db.execute(
        select(Expense)
        .where(Expense.group_id == group_id)
        .order_by(Expense.expense_date.desc(), Expense.created_at.desc())
        .offset(offset)
        .limit(limit)
        .options(
            selectinload(Expense.paid_by_user),
            selectinload(Expense.splits).selectinload(ExpenseSplit.user),
        ),
    )
    expenses = result.scalars().unique().all()
    
    return [ExpenseResponse.model_validate(expense) for expense in expenses]


@router.get('/{group_id}/expenses/{expense_id}', response_model=ExpenseResponse)
async def get_expense(
    group_id: int,
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ExpenseResponse:
    """
    Get expense details.
    
    Args:
        group_id: Group ID
        expense_id: Expense ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Expense details with splits
        
    Raises:
        HTTPException: If expense not found or user not a member
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Get expense
    result = await db.execute(
        select(Expense)
        .where(Expense.id == expense_id, Expense.group_id == group_id)
        .options(
            selectinload(Expense.paid_by_user),
            selectinload(Expense.splits).selectinload(ExpenseSplit.user),
        ),
    )
    expense = result.scalar_one_or_none()
    
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Expense {expense_id} not found',
        )
    
    return ExpenseResponse.model_validate(expense)


@router.put('/{group_id}/expenses/{expense_id}', response_model=ExpenseResponse)
async def update_expense(
    group_id: int,
    expense_id: int,
    expense_data: ExpenseUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ExpenseResponse:
    """
    Update an expense for a group.
    
    Args:
        group_id: Group ID
        expense_id: Expense ID
        expense_data: Expense update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated expense with splits
        
    Raises:
        HTTPException: If expense not found, user not a member, or validation fails
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Get expense
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.group_id == group_id,
        ),
    )
    expense = result.scalar_one_or_none()
    
    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f'Expense {expense_id} not found',
        )
    
    # Validate amount
    if expense_data.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Amount must be greater than 0',
        )
    
    # Determine who paid for the expense
    paid_by_user_id = expense_data.paid_by_user_id or expense.paid_by_user_id
    
    # Validate that paid_by_user_id is a member of the group
    if paid_by_user_id != current_user.id:
        result = await db.execute(
            select(GroupMember).where(
                GroupMember.group_id == group_id,
                GroupMember.user_id == paid_by_user_id,
            ),
        )
        if result.scalar_one_or_none() is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'User {paid_by_user_id} is not a member of this group',
            )
    
    # Update expense fields
    expense.amount = expense_data.amount
    expense.currency = expense_data.currency
    expense.description = expense_data.description
    expense.expense_date = expense_data.expense_date
    expense.paid_by_user_id = paid_by_user_id
    
    # Delete existing splits
    await db.execute(
        delete(ExpenseSplit).where(ExpenseSplit.expense_id == expense_id),
    )
    await db.flush()
    
    # Create new splits
    if expense_data.split_type == 'equal':
        await create_equal_split(expense.id, group_id, expense_data.amount, db)
    elif expense_data.split_type == 'custom':
        if not expense_data.splits:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Custom splits must be provided for custom split type',
            )
        
        # Process splits: convert percentages to amounts if needed
        splits_data: list[dict[str, int | Decimal]] = []
        total_splits = Decimal('0')
        total_percentage = Decimal('0')
        
        for split in expense_data.splits:
            if split.percentage is not None:
                # Calculate amount from percentage
                amount_owed = (expense_data.amount * split.percentage) / Decimal('100')
                total_percentage += split.percentage
                splits_data.append({'user_id': split.user_id, 'amount_owed': amount_owed})
                total_splits += amount_owed
            elif split.amount_owed is not None:
                splits_data.append({'user_id': split.user_id, 'amount_owed': split.amount_owed})
                total_splits += split.amount_owed
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Split for user {split.user_id} must have either amount_owed or percentage',
                )
        
        # Validate: if using percentages, they should sum to 100; if using amounts, they should sum to expense amount
        if any(split.percentage is not None for split in expense_data.splits):
            # Using percentages
            if abs(total_percentage - Decimal('100')) > Decimal('0.01'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Percentages sum ({total_percentage}) must equal 100%',
                )
        else:
            # Using amounts
            if abs(total_splits - expense_data.amount) > Decimal('0.01'):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f'Splits sum ({total_splits}) must equal expense amount ({expense_data.amount})',
                )
        
        await create_custom_split(expense.id, splits_data, db)
    
    await db.commit()
    await db.refresh(expense)
    
    # Load relationships for response
    await db.refresh(expense, ['paid_by_user', 'splits'])
    from app.models.expense import ExpenseSplit as ExpenseSplitModel
    for split_item in expense.splits:
        if isinstance(split_item, ExpenseSplitModel):
            await db.refresh(split_item, ['user'])
    
    return ExpenseResponse.model_validate(expense)


@router.get('/{group_id}/balance', response_model=GroupBalanceResponse)
async def get_balance(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GroupBalanceResponse:
    """
    Get balance summary for a group.
    
    Args:
        group_id: Group ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Balance summary showing amounts owed between members
        
    Raises:
        HTTPException: If group not found or user not a member
    """
    # Check membership
    await is_group_member(group_id, current_user.id, db)
    
    # Calculate balances (grouped by currency)
    balances_dict = await calculate_group_balance(group_id, db)
    
    # Get user info for all users in balances
    user_ids = set()
    for debtor_id, currencies in balances_dict.items():
        user_ids.add(debtor_id)
        for currency, owed_to in currencies.items():
            user_ids.update(owed_to.keys())
    
    # Fetch user details
    users_result = await db.execute(select(User).where(User.id.in_(user_ids)))
    users = {user.id: user for user in users_result.scalars().all()}
    
    # Build balance summary
    from app.schemas.expense import BalanceSummary
    
    balance_summaries = []
    for debtor_id, currencies in balances_dict.items():
        if debtor_id in users:
            # Keep Decimal values (Pydantic will serialize them correctly)
            balances_by_currency: dict[str, dict[int, Decimal]] = {
                currency: dict(owed_to)
                for currency, owed_to in currencies.items()
            }
            summary = BalanceSummary(
                user_id=debtor_id,
                username=users[debtor_id].username,
                balances_by_currency=balances_by_currency,
            )
            balance_summaries.append(summary)
    
    return GroupBalanceResponse(group_id=group_id, balances=balance_summaries)
