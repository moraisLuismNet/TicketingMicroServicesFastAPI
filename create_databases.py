"""
create_databases.py
Creates the PostgreSQL database for every microservice (if it does not exist).

Delegates to each service's own `scripts/create_db.py`, which reads that
service's `.env` and connects to the maintenance `postgres` database to
create the application database when missing.

Usage:
    python create_databases.py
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
    print("Creating microservice databases...\n")
    for name in SERVICES:
        script = BASE_DIR / name / "scripts" / "create_db.py"
        print(f"* {name}")
        result = subprocess.run(
            [sys.executable, str(script)], cwd=str(BASE_DIR / name)
        )
        if result.returncode != 0:
            print(f"  [ERROR] Failed to create database for {name}\n")
            raise SystemExit(1)
        print()
    print("Done. All databases are in place.")


if __name__ == "__main__":
    main()
