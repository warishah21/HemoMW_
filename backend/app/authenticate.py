from datetime import timedelta
from fastapi import APIRouter,BackgroundTasks, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import AuditLog, User, utcnow,PasswordResetRequest
from .notifications import deliver, notify_admins
from .schema import ChangePasswordRequest, ForgotPasswordRequest, LoginRequest, MeOut, UserOut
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

def set_session_cookie(response: Response, user: User) -> None:
    token = createToken(user)
    expiry_seconds = settings.session_minutes * 60
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=expiry_seconds,
        httponly=True,     
        samesite="strict", 
        secure=settings.cookie_secure,
    )


def can_change_password(user: User) -> bool:
    raw_roles = settings.self_service_password_roles.split(",")
    allowed_roles = []
    for role in raw_roles:
        clean_role = role.strip()
        if clean_role != "":
            allowed_roles.append(clean_role)
    if user.role in allowed_roles:
        return True
    else:
        return False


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
    set_session_cookie(response, user)
    return user

@router.post("/forgot-password", status_code=202)
def forgot_password(data: ForgotPasswordRequest,request: Request,background: BackgroundTasks,db: Session = Depends(get_db),):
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
        notification_id = notify_admins(
            db, "password_reset_requested",
            f"{user.full_name} ({user.email}) requested a password reset.", user.id,
        )
        db.commit()
        background.add_task(deliver, notification_id)

    return generic_response


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return MeOut(**UserOut.model_validate(user).model_dump(), can_change_password=can_change_password(user))

@router.post("/change-password")
def change_password(
    data: ChangePasswordRequest,
    request: Request,
    response: Response,
    background: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not can_change_password(user):
        audit(db, request, "password_change_blocked", user)
        db.commit()
        raise HTTPException(403, "Password changes are handled by an administrator")
    if user.locked_until and user.locked_until > utcnow():
        raise HTTPException(429, "Too many failed attempts. Try again later.")

    if not password_hasher.verify(data.current_password, user.password_hash):
        # A stolen session must not be able to guess the current password freely
        user.failed_logins += 1
        if user.failed_logins >= settings.maxLoginFails:
            user.locked_until = utcnow() + timedelta(minutes=settings.lockoutMinutes)
            user.failed_logins = 0
        audit(db, request, "password_change_failed", user)
        db.commit()
        raise HTTPException(400, "Current password is incorrect")
    if data.new_password == data.current_password:
        raise HTTPException(400, "The new password must be different from the current one")

    user.password_hash = password_hasher.hash(data.new_password)
    user.failed_logins = 0
    user.locked_until = None
    user.token_version += 1  # signs out every other device
    for pending in db.scalars(
        select(PasswordResetRequest).where(
            PasswordResetRequest.user_id == user.id, PasswordResetRequest.resolved_at.is_(None)
        )
    ):
        pending.resolved_at = utcnow()
    audit(db, request, "password_changed", user)
    notification_id = notify_admins(
        db, "password_changed", f"{user.full_name} ({user.email}) changed their password.", user.id
    )
    db.commit()
    background.add_task(deliver, notification_id)

    set_session_cookie(response, user) 
    return {"detail": "Password updated"}

@router.post("/logout", status_code=204)
def logout(request: Request,response: Response,user: User = Depends(get_current_user),db: Session = Depends(get_db),):
    user.token_version += 1 
    audit(db, request, "logout", user)
    db.commit()
    response.delete_cookie(COOKIE_NAME)
