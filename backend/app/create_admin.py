
from getpass import getpass

from sqlalchemy import select

from app.database import SessionLocal
from app.models import User
from app.security import hash_password


def create_admin():

    print("\n=== PriceWise AI Admin Setup ===")

    full_name = input("Admin Name: ").strip()
    email = input("Admin Email: ").strip().lower()
    password = getpass("Admin Password: ")

    if len(full_name) < 2 or "@" not in email:
        print("Invalid name or email")
        return

    if len(password) < 8:
        print("Password must be at least 8 characters")
        return

    with SessionLocal() as db:

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("This email already exists.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin account created successfully!")


if __name__ == "__main__":
    create_admin()
