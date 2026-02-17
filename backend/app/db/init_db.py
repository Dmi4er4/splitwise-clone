"""
Database initialization script.
"""
import asyncio

from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.database import Base
# Import all models to ensure they're registered with Base.metadata
from app.models import User, Group, GroupMember, Expense, ExpenseSplit  # noqa: F401


async def init_db() -> None:
    """
    Initialize database - create all tables.
    """
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print('Database initialized successfully!')


if __name__ == '__main__':
    asyncio.run(init_db())

