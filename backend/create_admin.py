
from getpass import getpass

from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import User


def create_admin():
    db = SessionLocal()

    try:
        # Ensure database tables exist
        from app.core.database import Base, engine
        Base.metadata.create_all(bind=engine)

        existing_admin = db.scalar(
            select(User).where(User.role == "admin")
        )

        if existing_admin:
            print("An Admin account already exists.")
            print("Admin email:", existing_admin.email)
            return

        print("\n===== CREATE INITIAL ADMIN =====")

        name = input("Admin name: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass("Admin password: ")
        confirm_password = getpass("Confirm password: ")

        if len(name) < 2:
            print("Name must contain at least 2 characters.")
            return

        if len(password) < 8 or len(password) > 128:
            print("Password must contain 8 to 128 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        existing_user = db.scalar(
            select(User).where(User.email == email)
        )

        if existing_user:
            print("This email is already registered.")
            print("Choose another email for the Admin account.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: admin")

    except Exception as exc:
        db.rollback()
        print("Admin creation failed:", str(exc))

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
