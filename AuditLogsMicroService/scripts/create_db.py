import asyncio
import re
import sys
import urllib.parse
from pathlib import Path

import asyncpg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.config.settings import settings  # noqa: E402


async def main() -> None:
    parsed = urllib.parse.urlparse(settings.DATABASE_URL)
    db_name = parsed.path.lstrip("/") if parsed.path else ""
    if not db_name:
        raise SystemExit("Could not determine database name from DATABASE_URL")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", db_name):
        raise SystemExit(f"Invalid database name in DATABASE_URL: {db_name}")

    conn = await asyncpg.connect(
        user=parsed.username or "postgres",
        password=parsed.password or "",
        database="postgres",
        host=parsed.hostname or "localhost",
        port=parsed.port or 5432,
    )
    try:
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", db_name
        )
        if exists:
            print(f"Database {db_name} already exists")
        else:
            await conn.execute(f'CREATE DATABASE "{db_name}"')
            print(f"Database {db_name} created")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
