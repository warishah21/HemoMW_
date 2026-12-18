import json
import logging
import smtplib
import time
import urllib.request
from datetime import datetime
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import ForeignKey, String, func, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from .config import settings
from .db import Base, SessionLocal, get_db
from .models import User, utcnow
from .security import require_role

log = logging.getLogger("hemomw.notify")

ATTEMPTS = 3
RETRY_DELAY = 1.0  # seconds, multiplied by the attempt number


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(40))
    message: Mapped[str] = mapped_column(String(255))
    subject_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(default=utcnow, index=True)
    # pending -> sent | skipped (not configured) | failed: <reason>
    email_status: Mapped[str] = mapped_column(String(255), default="pending")
    webhook_status: Mapped[str] = mapped_column(String(255), default="pending")


class NotificationRead(Base):
    """Read state is per admin, so one admin reading it does not hide it from the other."""

    __tablename__ = "notification_reads"

    notification_id: Mapped[int] = mapped_column(ForeignKey("notifications.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)


def notify_admins(db: Session, kind: str, message: str, subject_user_id: int | None = None) -> int:
    """Store the notification (caller commits), then call deliver(id) in the background."""
    notification = Notification(kind=kind, message=message[:255], subject_user_id=subject_user_id)
    db.add(notification)
    db.flush()
    return notification.id


# ---------- external delivery ----------
def _with_retries(action) -> str:
    error = ""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            action()
            return "sent"
        except Exception as exc:  # noqa: BLE001 - any failure must be recorded, not raised
            error = f"{type(exc).__name__}: {exc}"[:200]
            log.warning("notification delivery attempt %s failed: %s", attempt, error)
            if attempt < ATTEMPTS:
                time.sleep(RETRY_DELAY * attempt)
    return f"failed: {error}"


def _send_email(recipients: list[str], notification: Notification) -> str:
    if not settings.smtp_host or not recipients:
        return "skipped"
    sender = settings.smtp_from or settings.smtp_user or "hemomw@localhost"

    def send():
        msg = EmailMessage()
        msg["Subject"] = "[HemoMW] " + notification.kind.replace("_", " ").capitalize()
        msg["From"] = sender
        msg["To"] = sender
        msg["Bcc"] = ", ".join(recipients)
        msg.set_content(
            f"{notification.message}\n\nOpen User Management in HemoMW to review it.\n"
            "This is an automated message. It never contains passwords."
        )
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as smtp:
            if settings.smtp_starttls:
                smtp.starttls()
            if settings.smtp_user:
                smtp.login(settings.smtp_user, settings.smtp_password or "")
            smtp.send_message(msg)

    return _with_retries(send)


def _send_webhook(notification: Notification) -> str:
    url = settings.notify_webhook_url
    if not url:
        return "skipped"
    if not url.startswith(("http://", "https://")):
        return "failed: webhook URL must start with http:// or https://"

    def post():
        text = f"[HemoMW] {notification.message}"
        body = json.dumps(
            # "text" is read by Slack and Teams, "content" by Discord
            {"text": text, "content": text, "kind": notification.kind,
             "created_at": notification.created_at.isoformat() + "Z"}
        ).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as res:
            if res.status >= 300:
                raise RuntimeError(f"HTTP {res.status}")

    return _with_retries(post)


def deliver(notification_id: int) -> None:
    """Background task: email and webhook. Never raises."""
    try:
        with SessionLocal() as db:
            notification = db.get(Notification, notification_id)
            if not notification:
                return
            recipients = list(
                db.scalars(select(User.email).where(User.role == "admin", User.is_active.is_(True)))
            )
            notification.email_status = _send_email(recipients, notification)
            notification.webhook_status = _send_webhook(notification)
            db.commit()
    except Exception:  # noqa: BLE001
        log.exception("notification %s delivery crashed", notification_id)


# ---------- in-app API (admins only) ----------
router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("")
def list_notifications(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    read_ids = set(
        db.scalars(select(NotificationRead.notification_id).where(NotificationRead.user_id == admin.id))
    )
    total = db.scalar(select(func.count()).select_from(Notification)) or 0
    items = db.scalars(select(Notification).order_by(Notification.id.desc()).limit(30)).all()
    return {
        "unread": total - len(read_ids),
        "items": [
            {
                "id": n.id,
                "kind": n.kind,
                "message": n.message,
                "created_at": n.created_at,
                "read": n.id in read_ids,
                "email_status": n.email_status,
                "webhook_status": n.webhook_status,
            }
            for n in items
        ],
    }


@router.post("/read-all", status_code=204)
def read_all(admin: User = Depends(require_role("admin")), db: Session = Depends(get_db)):
    read_ids = set(
        db.scalars(select(NotificationRead.notification_id).where(NotificationRead.user_id == admin.id))
    )
    for nid in db.scalars(select(Notification.id)):
        if nid not in read_ids:
            db.add(NotificationRead(notification_id=nid, user_id=admin.id))
    db.commit()


@router.post("/{notification_id}/read", status_code=204)
def read_one(
    notification_id: int,
    admin: User = Depends(require_role("admin")),
    db: Session = Depends(get_db),
):
    if not db.get(Notification, notification_id):
        raise HTTPException(404, "Notification not found")
    if not db.get(NotificationRead, (notification_id, admin.id)):
        db.add(NotificationRead(notification_id=notification_id, user_id=admin.id))
        db.commit()
