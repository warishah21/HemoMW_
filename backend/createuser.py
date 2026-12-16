"""Create a staff account: python create_user.py"""
from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import select

from app.db import Base, SessionLocal, engine
from app.models import User
from app.security import password_hasher


def main():
    Base.metadata.create_all(engine)

    name = input("Full name: ").strip()
    try:
        email = TypeAdapter(EmailStr).validate_python(input("Email: ").strip()).lower()
    except ValidationError:
        raise SystemExit("Invalid Email Address")
    role = input("Role (admin/staff) [staff]: ").strip().lower() or "staff"
    password = getpass("Password (min 8 characters, typing is hidden): ")

    if not name or role not in ("admin", "staff") or len(password) < 8:
        raise SystemExit("Name is required, role must be admin or staff, "
                         "and the password needs 8+ characters.")
    if password != getpass("Confirm password: "):
        raise SystemExit("The password does not match")

    with SessionLocal() as db:
        if db.scalar(select(User).where(User.email == email)):
            raise SystemExit("A user with that email already exists.")
        db.add(User(full_name=name, email=email, role=role,password_hash=password_hasher.hash(password)))
        db.commit()
    print(f"Created {role} account for {email}")

if __name__ == "__main__":
    main()

