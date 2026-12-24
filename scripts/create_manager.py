from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.exc import IntegrityError

import app.core.models
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.auth.enums import UserRole
from app.modules.auth.model import User
from app.modules.auth.repository import UserRepository


def main() -> None:
    try:
        email = str(
            TypeAdapter(EmailStr).validate_python(
                input("Manager email: ").strip()
            )
        ).lower()
    except ValidationError:
        raise SystemExit("Invalid email address")

    if len(email) > 255:
        raise SystemExit("Email is too long")

    password = getpass("Password: ")
    confirmation = getpass("Confirm password: ")

    if password != confirmation:
        raise SystemExit("Passwords do not match")

    if not 12 <= len(password) <= 128:
        raise SystemExit("Password must contain 12 to 128 characters")

    with SessionLocal() as db:
        repository = UserRepository(db)

        if repository.get_by_email(email):
            raise SystemExit("Email already registered")

        manager = User(
            email=email,
            password_hash=hash_password(password),
            role=UserRole.GESTIONNAIRE,
            is_active=True,
        )

        try:
            repository.create(manager)
            db.commit()
        except IntegrityError:
            db.rollback()
            raise SystemExit("Unable to create manager")

        print("Manager account created successfully.")


if __name__ == "__main__":
    main()