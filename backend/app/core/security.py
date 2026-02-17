"""
Security utilities for password hashing and JWT tokens.
"""
import hashlib
from datetime import datetime, timedelta
from typing import Any

import bcrypt
from jose import JWTError, jwt

from app.config import settings


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    
    Since we always pre-hash passwords with SHA-256 before bcrypt,
    we need to do the same when verifying.
    
    Args:
        plain_password: Plain text password
        hashed_password: Hashed password
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Pre-hash with SHA-256 to match the hashing process
        password_bytes = plain_password.encode('utf-8')
        sha256_hash = hashlib.sha256(password_bytes).hexdigest()
        # Convert to bytes for bcrypt
        sha256_bytes = sha256_hash.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(sha256_bytes, hashed_bytes)
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    """
    Hash a password.
    
    To support passwords longer than bcrypt's 72-byte limit, we always
    pre-hash the password with SHA-256 first, then hash the result with bcrypt.
    This ensures all passwords are handled consistently and securely.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password
    """
    # Always pre-hash with SHA-256 to handle long passwords and ensure consistency
    password_bytes = password.encode('utf-8')
    sha256_hash = hashlib.sha256(password_bytes).hexdigest()
    # SHA-256 hex digest is always 64 characters (64 bytes), safe for bcrypt
    # Convert to bytes for bcrypt
    sha256_bytes = sha256_hash.encode('utf-8')
    # Generate salt and hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(sha256_bytes, salt)
    # Return as string
    return hashed.decode('utf-8')


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None) -> str:
    """
    Create a JWT access token.
    
    Args:
        data: Data to encode in the token
        expires_delta: Optional expiration time delta
        
    Returns:
        Encoded JWT token
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({'exp': expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any] | None:
    """
    Decode a JWT access token.
    
    Args:
        token: JWT token to decode
        
    Returns:
        Decoded token data or None if invalid
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

