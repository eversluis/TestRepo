"""
Database initialization script.
Run this script to create all database tables.

Usage:
    python init_db.py
"""

import asyncio
from app.database import engine, Base
from app.models import User


async def init_db():
    """Initialize the database by creating all tables."""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully!")


async def drop_db():
    """Drop all database tables. Use with caution!"""
    print("Dropping all database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    print("Database tables dropped successfully!")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--drop":
        print("WARNING: This will drop all tables and delete all data!")
        confirm = input("Are you sure? Type 'yes' to confirm: ")
        if confirm.lower() == "yes":
            asyncio.run(drop_db())
        else:
            print("Aborted.")
    else:
        asyncio.run(init_db())
