"""
Expense-related Pydantic schemas.
"""
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field, model_validator
from typing import Any

from app.schemas.user import UserResponse


class ExpenseBase(BaseModel):
    """Base expense schema."""
    
    amount: Decimal = Field(..., gt=0)
    currency: str = Field(default='USD', pattern='^[A-Z]{3}$', description='ISO 4217 currency code')
    description: str = Field(..., min_length=1, max_length=500)
    expense_date: date


class ExpenseSplitCreate(BaseModel):
    """Schema for creating a custom expense split."""
    
    user_id: int
    amount_owed: Decimal | None = Field(None, ge=0)
    percentage: Decimal | None = Field(None, ge=0, le=100)
    
    @model_validator(mode='after')
    def validate_split(self) -> 'ExpenseSplitCreate':
        """Validate that either amount_owed or percentage is provided, but not both."""
        if self.amount_owed is None and self.percentage is None:
            raise ValueError('Either amount_owed or percentage must be provided')
        if self.amount_owed is not None and self.percentage is not None:
            raise ValueError('Cannot provide both amount_owed and percentage')
        return self


class ExpenseCreate(ExpenseBase):
    """Schema for creating an expense."""
    
    split_type: str = Field(..., pattern='^(equal|custom)$')
    splits: list[ExpenseSplitCreate] | None = None
    paid_by_user_id: int | None = None  # Optional: if not provided, uses current user


class ExpenseUpdate(ExpenseBase):
    """Schema for updating an expense."""
    
    split_type: str = Field(..., pattern='^(equal|custom)$')
    splits: list[ExpenseSplitCreate] | None = None
    paid_by_user_id: int | None = None  # Optional: if not provided, uses current user


class ExpenseSplitResponse(BaseModel):
    """Schema for expense split response."""
    
    id: int
    expense_id: int
    user_id: int
    amount_owed: Decimal
    is_settled: bool
    user: UserResponse
    
    model_config = {'from_attributes': True}


class ExpenseResponse(ExpenseBase):
    """Schema for expense response."""
    
    id: int
    group_id: int
    paid_by_user_id: int
    created_at: datetime
    updated_at: datetime
    paid_by_user: UserResponse
    splits: list[ExpenseSplitResponse] = []
    
    model_config = {'from_attributes': True}


class BalanceSummary(BaseModel):
    """Schema for balance summary between users."""
    
    user_id: int
    username: str
    balances_by_currency: dict[str, dict[int, Decimal]] = Field(
        default_factory=dict
    )  # {currency: {owed_to_user_id: amount}}


class GroupBalanceResponse(BaseModel):
    """Schema for group balance response."""
    
    group_id: int
    balances: list[BalanceSummary] = []
