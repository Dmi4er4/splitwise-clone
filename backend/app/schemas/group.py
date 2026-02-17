"""
Group-related Pydantic schemas.
"""
from datetime import datetime

from pydantic import BaseModel, Field

from app.schemas.user import UserResponse


class GroupBase(BaseModel):
    """Base group schema."""
    
    name: str = Field(..., min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class GroupCreate(GroupBase):
    """Schema for creating a group."""
    pass


class GroupUpdate(GroupBase):
    """Schema for updating a group."""
    pass


class GroupMemberResponse(BaseModel):
    """Schema for group member response."""
    
    id: int
    user_id: int
    group_id: int
    role: str
    joined_at: datetime
    user: UserResponse
    
    model_config = {'from_attributes': True}


class GroupResponse(GroupBase):
    """Schema for group response."""
    
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime
    members: list[GroupMemberResponse] = []
    
    model_config = {'from_attributes': True}


class GroupMemberAdd(BaseModel):
    """Schema for adding a member to a group."""
    
    user_id: int | None = None
    username: str | None = Field(None, min_length=3, max_length=50)
    email: str | None = Field(None, max_length=100)
