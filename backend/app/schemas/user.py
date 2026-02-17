"""
User-related Pydantic schemas.
"""
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base user schema."""
    
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str | None = Field(None, max_length=100)


class UserCreate(UserBase):
    """Schema for user registration."""
    
    password: str = Field(..., min_length=8, max_length=200)  # Longer passwords supported via SHA-256 pre-hashing


class UserUpdate(BaseModel):
    """Schema for user profile update."""
    
    email: EmailStr | None = None
    full_name: str | None = Field(None, max_length=100)


class UserLogin(BaseModel):
    """Schema for user login."""
    
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=200)  # Longer passwords supported via SHA-256 pre-hashing


class UserResponse(UserBase):
    """Schema for user response (excludes password)."""
    
    id: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {'from_attributes': True}


class Token(BaseModel):
    """Schema for JWT token response."""
    
    access_token: str
    token_type: str = 'bearer'
