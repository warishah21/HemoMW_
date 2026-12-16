from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import AuditLog, User, utcnow,PasswordResetRequest
from .schema import LoginRequest, UserOut,ForgotPasswordRequest
from .security import (COOKIE_NAME,DUMMY_HASH,createToken,get_current_user,password_hasher,)

router = APIRouter(prefix="/api/auth", tags=["auth"])
def audit(db: Session, request: Request, action: str, user=None, detail=None):
    db.add(
        AuditLog(
            user_id=user.id if user else None,
            action=action,
            detail=detail,
            ip_address=request.client.host if request.client else None,
        )
    )


@router.post("/login",response_model=UserOut)
def login(data: LoginRequest, request: Request, response: Response, db: Session=Depends(get_db)):
    email = data.email.lower()
    user = db.scalar(select(User).where(User.email == email).with_for_update())

    if user and user.locked_until and user.locked_until > utcnow():
        audit(db, request, "login_blocked", user)
        db.commit()
        raise HTTPException(429, "Too many attempts. Try again later.")

    valid = password_hasher.verify(
        data.password, user.password_hash if user else DUMMY_HASH
    )

    if not user or not valid or not user.is_active:
        if user and not valid:
            user.failed_logins += 1
            if user.failed_logins >= settings.maxLoginFails:
                user.locked_until = utcnow() + timedelta(
                    minutes=settings.lockoutMinutes
                )
                user.failed_logins = 0
        audit(db, request, "login_failed", user, detail=email[:255])
        db.commit()
        raise HTTPException(401, "Invalid email or password")

    user.failed_logins = 0
    user.locked_until = None
    user.last_login_at = utcnow()
    audit(db, request, "login_success", user)
    db.commit()

    response.set_cookie(COOKIE_NAME,createToken(user),max_age=settings.session_minutes * 60,httponly=True, samesite="strict",secure=settings.cookie_secure,)
    return user

@router.post("/forgot-password", status_code=202)
def forgot_password(data: ForgotPasswordRequest,request: Request,db: Session = Depends(get_db),):
    generic_response = {
        "detail": (
            "If this email belongs to a staff account, the administrator "
            "has been notified and will give you a new password."
        )
    }

    cleaned_email = data.email.strip().lower()
    user_query = select(User).where(User.email == cleaned_email)
    user = db.scalar(user_query)
    if user is None:
        return generic_response

    if user.role != "staff" or not user.is_active:
        return generic_response

    existing_request_query = select(PasswordResetRequest).where(
        PasswordResetRequest.user_id == user.id,
        PasswordResetRequest.resolved_at.is_(None),
    )
    existing_request = db.scalar(existing_request_query)
    if existing_request is None:
        new_request = PasswordResetRequest(user_id=user.id)
        db.add(new_request)
        audit(db, request, "password_reset_requested", user)
        db.commit()

    return generic_response


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/logout", status_code=204)
def logout(request: Request,response: Response,user: User = Depends(get_current_user),db: Session = Depends(get_db),):
    user.token_version += 1 
    audit(db, request, "logout", user)
    db.commit()
    response.delete_cookie(COOKIE_NAME)
