import asyncio
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402

from src.core.config.settings import settings  # noqa: E402


def run_migrations() -> None:
    cfg = Config(str(BASE_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BASE_DIR / "alembic"))
    cfg.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    command.upgrade(cfg, "head")
    print("Migrations applied")


def main() -> None:
    run_migrations()


if __name__ == "__main__":
    main()
