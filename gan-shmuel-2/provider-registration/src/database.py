import json
import logging
from typing import Optional, Any
import asyncpg
from .config import settings

logger = logging.getLogger(__name__)

_pool: Optional[asyncpg.Pool] = None


async def _init_connection(conn: asyncpg.Connection) -> None:
    """Register JSONB codec so asyncpg decodes JSONB columns to Python objects."""
    await conn.set_type_codec(
        "jsonb",
        encoder=json.dumps,
        decoder=json.loads,
        schema="pg_catalog",
    )


async def initialize_pool() -> None:
    global _pool
    _pool = await asyncpg.create_pool(
        host=settings.db_host,
        port=settings.db_port,
        user=settings.db_user,
        password=settings.db_password,
        database=settings.db_name,
        min_size=2,
        max_size=10,
        init=_init_connection,
    )
    logger.info("asyncpg connection pool initialized")


async def close_pool() -> None:
    global _pool
    if _pool:
        await _pool.close()
        logger.info("asyncpg connection pool closed")


async def execute_query(
    query: str,
    *args: Any,
    fetch_one: bool = False,
    fetch_all: bool = False,
) -> Any:
    if _pool is None:
        raise RuntimeError("Database pool not initialized")
    async with _pool.acquire() as conn:
        if fetch_one:
            return await conn.fetchrow(query, *args)
        elif fetch_all:
            return await conn.fetch(query, *args)
        else:
            return await conn.execute(query, *args)


async def health_check() -> bool:
    try:
        result = await execute_query("SELECT 1", fetch_one=True)
        return result is not None
    except Exception as e:
        logger.error(f"DB health check failed: {e}")
        return False
