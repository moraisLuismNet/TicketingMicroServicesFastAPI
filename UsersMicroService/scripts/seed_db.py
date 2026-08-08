import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402

from src.core.config.database import AsyncSessionLocal  # noqa: E402
from src.core.config.settings import settings  # noqa: E402
from src.services.seed_service import SeedService  # noqa: E402


def run_migrations() -> None:
    cfg = Config(str(BASE_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BASE_DIR / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    command.upgrade(cfg, "head")
    print("Migrations applied")


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        try:
            service = SeedService(session)
            created, updated = await service.seed()
            await session.commit()
            print(f"Seeded users: {created} created, {updated} updated")
        except Exception:
            await session.rollback()
            raise


def main() -> None:
    run_migrations()
    asyncio.run(seed())


if __name__ == "__main__":
    main()
