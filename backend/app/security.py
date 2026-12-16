from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException, Request
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import User
COOKIE_NAME = "hemomw_session"
ALGORITHM = "HS256"

password_hasher = PasswordHash.recommended()  
DUMMY_HASH = password_hasher.hash("not-a-real-password")

def createToken(user:User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.session_minutes)
    payload = {"sub": str(user.id), "ver": user.token_version, "exp": expires}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    error = HTTPException(401, "Not authenticated")
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise error
    try:
        payload = jwt.decode(token,settings.secret_key,algorithms=[ALGORITHM],options={"require": ["sub", "ver", "exp"]},)
    except jwt.InvalidTokenError:
        raise error
    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active or user.token_version != payload["ver"]:
        raise error
    return user


def require_role(*roles: str):
    def check(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "You cannot perform this action!")
        return user

    return check