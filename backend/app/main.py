"""
FastAPI application entry point.
"""
from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.api import auth, groups, expenses
from app.config import settings
from app.core.exceptions import (
    InvalidCredentialsError,
    NotGroupAdminError,
    NotGroupMemberError,
    UserAlreadyExistsError,
    UserNotFoundError,
)

app = FastAPI(
    title='Splitwise Clone API',
    description='API for managing split expenses between group members',
    version='1.0.0',
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# Include routers
app.include_router(auth.router, prefix='/api/auth', tags=['authentication'])
app.include_router(groups.router, prefix='/api/groups', tags=['groups'])
app.include_router(expenses.router, prefix='/api/groups', tags=['expenses'])


# Exception handlers
@app.exception_handler(UserNotFoundError)
async def user_not_found_handler(request: Request, exc: UserNotFoundError) -> JSONResponse:
    """Handle UserNotFoundError."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={'detail': str(exc)},
    )


@app.exception_handler(UserAlreadyExistsError)
async def user_already_exists_handler(
    request: Request,
    exc: UserAlreadyExistsError,
) -> JSONResponse:
    """Handle UserAlreadyExistsError."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={'detail': str(exc)},
    )


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_handler(
    request: Request,
    exc: InvalidCredentialsError,
) -> JSONResponse:
    """Handle InvalidCredentialsError."""
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={'detail': str(exc)},
        headers={'WWW-Authenticate': 'Bearer'},
    )


@app.exception_handler(NotGroupMemberError)
async def not_group_member_handler(
    request: Request,
    exc: NotGroupMemberError,
) -> JSONResponse:
    """Handle NotGroupMemberError."""
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={'detail': str(exc)},
    )


@app.exception_handler(NotGroupAdminError)
async def not_group_admin_handler(
    request: Request,
    exc: NotGroupAdminError,
) -> JSONResponse:
    """Handle NotGroupAdminError."""
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={'detail': str(exc)},
    )


@app.get('/')
async def root() -> dict[str, str]:
    """
    Root endpoint.
    
    Returns:
        Welcome message
    """
    return {'message': 'Splitwise Clone API'}


@app.get('/health')
async def health() -> dict[str, str]:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    return {'status': 'healthy'}
