"""
run_migrations.py
Runs the database migrations (`alembic upgrade head`) and seeds the initial
reference data for every microservice.

Delegates to each service's own `scripts/seed_db.py`, which runs the Alembic
migrations and then inserts the seed data in an idempotent way.

Usage:
    python run_migrations.py
"""
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SERVICES = [
    "AuditLogsMicroService",
    "NotificationsMicroService",
    "TicketsMicroService",
    "UsersMicroService",
]


def main():
    print("Running migrations and seeding data...\n")
    for name in SERVICES:
        script = BASE_DIR / name / "scripts" / "seed_db.py"
        print(f"* {name}")
        result = subprocess.run(
            [sys.executable, str(script)], cwd=str(BASE_DIR / name)
        )
        if result.returncode != 0:
            print(f"  [ERROR] Failed to migrate/seed {name}\n")
            raise SystemExit(1)
        print()
    print("Done. All databases are migrated and seeded.")


if __name__ == "__main__":
    main()
