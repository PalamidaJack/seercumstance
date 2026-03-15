import os

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# DATABASE_URL examples:
#   Local dev:   sqlite+aiosqlite:///./seercumstance.db  (default)
#   Turso prod:  libsql+asyncio://[name]-[org].turso.io?authToken=[jwt]
DATABASE_URL = os.getenv(
    "DATABASE_URL", "sqlite+aiosqlite:///./seercumstance.db"
)

# Turso libsql URLs use the libsql+asyncio:// scheme (sqlalchemy-libsql package).
# Local SQLite uses aiosqlite (already in requirements).
engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    async with async_session() as session:
        yield session
