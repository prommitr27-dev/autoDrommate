"""Create the initial administrator interactively, without default credentials."""

from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db import get_engine
from app.models import User, UserRole


def main() -> None:
    username = input("Admin username: ").strip()
    full_name = input("Full name: ").strip()
    if not (1 <= len(username) <= 100 and 1 <= len(full_name) <= 200):
        raise SystemExit("Username must be 1–100 characters; full name 1–200 characters.")
    password = getpass("Password (at least 12 characters): ")
    if not 12 <= len(password) <= 1024:
        raise SystemExit("Password must be 12–1024 characters.")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords do not match.")
    with Session(get_engine()) as db:
        if db.scalar(select(User.id).where(User.role == UserRole.ADMIN)):
            raise SystemExit(
                "An administrator already exists; bootstrap is for initial setup only."
            )
        if db.scalar(select(User.id).where(User.username == username)):
            raise SystemExit("Username already exists.")
        db.add(
            User(
                username=username,
                full_name=full_name,
                password_hash=hash_password(password),
                role=UserRole.ADMIN,
                must_change_password=False,
            )
        )
        db.commit()
    print("Administrator created.")


if __name__ == "__main__":
    main()
