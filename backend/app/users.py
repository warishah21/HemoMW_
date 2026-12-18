from fastapi import APIRouter,BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .authenticate import audit
from .db import get_db
from .notifications import deliver, notify_admins
from .models import User,utcnow,PasswordResetRequest
from .schema import StaffCreate, StaffOut, StaffUpdate
from .security import password_hasher, require_role

router = APIRouter(prefix="/api/users", tags=["users"], dependencies=[Depends(require_role("admin"))])
@router.get("", response_model=list[StaffOut])
def list_users(db: Session = Depends(get_db)):
    users_query = select(User).order_by(User.created_at)
    users = db.scalars(users_query).all()
    pending_query = select(PasswordResetRequest.user_id).where(
        PasswordResetRequest.resolved_at.is_(None)
    )
    pending_user_ids = set(db.scalars(pending_query))
    result = []
    for user in users:
        staff_member = StaffOut.model_validate(user)
        has_pending_reset = user.id in pending_user_ids
        staff_member_with_status = staff_member.model_copy(
            update={"reset_requested": has_pending_reset}
        )
        result.append(staff_member_with_status)
    return result

@router.post("", response_model=StaffOut, status_code=201)
def create_user(data: StaffCreate,request: Request,admin: User = Depends(require_role("admin")),db: Session = Depends(get_db),):
    cleaned_name = data.full_name.strip()
    cleaned_email = data.email.strip().lower()
    hashed_password = password_hasher.hash(data.password)
    new_user = User(full_name=cleaned_name,email=cleaned_email,role="staff",password_hash=hashed_password,)
    db.add(new_user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()  
        raise HTTPException(status_code=409,detail="A user with that email already exists",)
    audit(db, request, "user_created", admin, new_user.email)
    db.commit()

    return new_user


@router.patch("/{user_id}", response_model=StaffOut)
def update_user(user_id: int,data: StaffUpdate,request: Request,background: BackgroundTasks,admin: User = Depends(require_role("admin")),db: Session = Depends(get_db),):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    if user.role == "admin":
        raise HTTPException(403, "Administrator accounts can only be managed from the server")

    changes = []
    if data.full_name is not None:
        cleaned_name = data.full_name.strip()
        if cleaned_name != user.full_name:
            user.full_name = cleaned_name
            changes.append("name changed")

    if data.email is not None:
        cleaned_email = data.email.strip().lower()
        if cleaned_email != user.email:
            user.email = cleaned_email
            changes.append("email changed")

    if data.is_active is not None and data.is_active != user.is_active:
        user.is_active = data.is_active
        status_label = "enabled" if data.is_active else "disabled"
        changes.append(status_label)

    if data.password:
        user.password_hash = password_hasher.hash(data.password)
        user.failed_logins = 0
        user.locked_until = None
        changes.append("password reset")
        reset_done = True
        open_requests_query = select(PasswordResetRequest).where(
            PasswordResetRequest.user_id == user.id,
            PasswordResetRequest.resolved_at.is_(None),
        )
        open_requests = db.scalars(open_requests_query)
        for reset_request in open_requests:
            reset_request.resolved_at = utcnow()

    if len(changes) > 0:
        user.token_version += 1 
        log_message = f"{user.email}: {', '.join(changes)}"
        audit(db, request, "user_updated", admin, log_message)
    notification_id = None
    if reset_done:
        audit(db, request, "password_reset_completed", admin, user.email)
        notification_id = notify_admins(
            db, "password_reset_completed",
            f"{admin.full_name} set a new password for {user.full_name} ({user.email}).", user.id,
        )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A user with that email already exists")
    if notification_id:
        background.add_task(deliver, notification_id)
    return user