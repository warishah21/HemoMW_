from getpass import getpass
from sqlalchemy import select
from app.db import SessionLocal
from app.models import User
from app.security import password_hasher

def main():
    email = input("Account email: ").strip().lower()
    password = getpass("New password (min 8 characters, typing is hidden): ")
    if len(password) < 8:
        raise SystemExit("The password needs 8+ characters.")
    if password != getpass("Confirm password: "):
        raise SystemExit("Passwords do not match.")

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        if not user:
            raise SystemExit("No account with that email.")
        user.password_hash = password_hasher.hash(password)
        user.failed_logins = 0
        user.locked_until = None
        user.token_version += 1  
        db.commit()
    print(f"Password updated for {email}")


if __name__ == "__main__":
    main()