"""
Expense and ExpenseSplit models.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import UniqueConstraint

from app.database import Base

if TYPE_CHECKING:
    from app.models.group import Group
    from app.models.user import User


class Expense(Base):
    """Expense model."""
    
    __tablename__ = 'expenses'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id'), index=True)
    paid_by_user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    currency: Mapped[str] = mapped_column(String(3), default='USD')  # ISO 4217 currency code
    description: Mapped[str] = mapped_column(String(500))
    expense_date: Mapped[date] = mapped_column(Date(), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    # Relationships
    group: Mapped['Group'] = relationship('Group', back_populates='expenses')
    paid_by_user: Mapped['User'] = relationship(
        'User',
        foreign_keys=[paid_by_user_id],
        back_populates='expenses_paid',
    )
    splits: Mapped[list['ExpenseSplit']] = relationship(
        'ExpenseSplit',
        back_populates='expense',
        cascade='all, delete-orphan',
    )
    
    def __repr__(self) -> str:
        return f'<Expense(id={self.id}, group_id={self.group_id}, amount={self.amount})>'


class ExpenseSplit(Base):
    """ExpenseSplit model - tracks how much each user owes for an expense."""
    
    __tablename__ = 'expense_splits'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    expense_id: Mapped[int] = mapped_column(ForeignKey('expenses.id'), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    amount_owed: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    is_settled: Mapped[bool] = mapped_column(default=False, index=True)
    
    # Relationships
    expense: Mapped['Expense'] = relationship('Expense', back_populates='splits')
    user: Mapped['User'] = relationship('User', back_populates='expense_splits')
    
    __table_args__ = (
        UniqueConstraint('expense_id', 'user_id', name='uq_expense_split'),
    )
    
    def __repr__(self) -> str:
        return (
            f'<ExpenseSplit(expense_id={self.expense_id}, '
            f'user_id={self.user_id}, amount_owed={self.amount_owed})>'
        )
