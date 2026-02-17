"""
Group and GroupMember models.
"""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import UniqueConstraint

from app.database import Base

if TYPE_CHECKING:
    from app.models.expense import Expense
    from app.models.user import User


class Group(Base):
    """Group model."""
    
    __tablename__ = 'groups'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_by: Mapped[int] = mapped_column(ForeignKey('users.id'))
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
    members: Mapped[list['GroupMember']] = relationship(
        'GroupMember',
        back_populates='group',
        cascade='all, delete-orphan',
    )
    expenses: Mapped[list['Expense']] = relationship(
        'Expense',
        back_populates='group',
        cascade='all, delete-orphan',
    )
    
    def __repr__(self) -> str:
        return f'<Group(id={self.id}, name={self.name})>'


class GroupMember(Base):
    """GroupMember model - association table for users and groups."""
    
    __tablename__ = 'group_members'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id'), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    role: Mapped[str] = mapped_column(String(20), default='member')  # 'member' or 'admin'
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    
    # Relationships
    group: Mapped['Group'] = relationship('Group', back_populates='members')
    user: Mapped['User'] = relationship('User', back_populates='group_memberships')
    
    __table_args__ = (
        UniqueConstraint('group_id', 'user_id', name='uq_group_member'),
    )
    
    def __repr__(self) -> str:
        return f'<GroupMember(group_id={self.group_id}, user_id={self.user_id}, role={self.role})>'
