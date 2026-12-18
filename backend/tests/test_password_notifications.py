import os

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import notifications
from app.config import settings
from app.db import Base, get_db
from app.main import app
from app.models import AuditLog, User
from app.notifications import Notification
from app.security import COOKIE_NAME, password_hasher

PW = "Correct-pass-1"
NEW = "Brand-new-pass-9"


class FakeSMTP:
    sent = []
    fail = False

    def __init__(self, host, port, timeout=None):
        if FakeSMTP.fail:
            raise ConnectionRefusedError("mail server down")

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def starttls(self):
        pass

    def login(self, user, password):
        pass

    def send_message(self, msg):
        FakeSMTP.sent.append(msg)


class FakeResponse:
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.fixture
def env(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        for name, role in (("admin1", "admin"), ("admin2", "admin"), ("sara", "staff")):
            db.add(User(full_name=name.title(), email=f"{name}@hemomw.com", role=role,
                        password_hash=password_hasher.hash(PW)))
        db.commit()

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    monkeypatch.setattr(notifications, "SessionLocal", Session)
    monkeypatch.setattr(notifications, "RETRY_DELAY", 0)
    monkeypatch.setattr(notifications.smtplib, "SMTP", FakeSMTP)
    FakeSMTP.sent, FakeSMTP.fail = [], False
    webhooks = []

    def fake_urlopen(req, timeout=None):
        webhooks.append(json.loads(req.data))
        return FakeResponse()

    monkeypatch.setattr(notifications.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(settings, "smtp_host", "smtp.test")
    monkeypatch.setattr(settings, "smtp_starttls", False)
    monkeypatch.setattr(settings, "notify_webhook_url", "https://hooks.test/x")
    monkeypatch.setattr(settings, "self_service_password_roles", "admin,staff")

    def login(name):
        c = TestClient(app)
        r = c.post("/api/auth/login", json={"email": f"{name}@hemomw.com", "password": PW})
        assert r.status_code == 200
        return c

    yield {"Session": Session, "login": login, "webhooks": webhooks, "anon": TestClient(app)}
    app.dependency_overrides.clear()


def rows(env, model):
    with env["Session"]() as db:
        return db.scalars(select(model)).all()


def actions(env):
    return [a.action for a in rows(env, AuditLog)]



def test_password_change_persists_and_signs_out_other_devices(env):
    phone, laptop = env["login"]("sara"), env["login"]("sara")
    res = phone.post("/api/auth/change-password", json={"current_password": PW, "new_password": NEW})
    assert res.status_code == 200
    assert phone.get("/api/auth/me").status_code == 200          
    assert laptop.get("/api/auth/me").status_code == 401        
    anon = env["anon"]
    assert anon.post("/api/auth/login", json={"email": "sara@hemomw.com", "password": PW}).status_code == 401
    assert anon.post("/api/auth/login", json={"email": "sara@hemomw.com", "password": NEW}).status_code == 200
    assert "password_changed" in actions(env)


def test_password_change_validation(env):
    sara = env["login"]("sara")
    wrong = sara.post("/api/auth/change-password", json={"current_password": "nope", "new_password": NEW})
    assert wrong.status_code == 400 and "password_change_failed" in actions(env)
    same = sara.post("/api/auth/change-password", json={"current_password": PW, "new_password": PW})
    assert same.status_code == 400
    short = sara.post("/api/auth/change-password", json={"current_password": PW, "new_password": "short"})
    assert short.status_code == 422
    assert env["anon"].post("/api/auth/change-password",
                            json={"current_password": PW, "new_password": NEW}).status_code == 401


def test_wrong_current_password_is_rate_limited(env):
    sara = env["login"]("sara")
    for _ in range(5):
        sara.post("/api/auth/change-password", json={"current_password": "nope", "new_password": NEW})
    locked = sara.post("/api/auth/change-password", json={"current_password": PW, "new_password": NEW})
    assert locked.status_code == 429


def test_role_gate_can_disable_staff_self_service(env, monkeypatch):
    monkeypatch.setattr(settings, "self_service_password_roles", "admin")
    sara, admin = env["login"]("sara"), env["login"]("admin1")
    assert sara.get("/api/auth/me").json()["can_change_password"] is False
    assert admin.get("/api/auth/me").json()["can_change_password"] is True
    blocked = sara.post("/api/auth/change-password", json={"current_password": PW, "new_password": NEW})
    assert blocked.status_code == 403 and "password_change_blocked" in actions(env)
    assert admin.post("/api/auth/change-password",
                      json={"current_password": PW, "new_password": NEW}).status_code == 200


def test_reset_request_notifies_admins_everywhere_once(env):
    anon = env["anon"]
    anon.post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})
    anon.post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})  
    anon.post("/api/auth/forgot-password", json={"email": "nobody@hemomw.com"}) 
    anon.post("/api/auth/forgot-password", json={"email": "admin1@hemomw.com"}) 
    notes = rows(env, Notification)
    assert [n.kind for n in notes] == ["password_reset_requested"]
    n = notes[0]
    assert n.email_status == "sent" and n.webhook_status == "sent"
    assert len(FakeSMTP.sent) == 1
    bcc = FakeSMTP.sent[0]["Bcc"]
    assert "admin1@hemomw.com" in bcc and "admin2@hemomw.com" in bcc and "sara@" not in bcc
    assert "Sara" in env["webhooks"][0]["text"] and env["webhooks"][0]["kind"] == "password_reset_requested"


def test_completion_and_self_change_are_audited_and_notified(env):
    anon, admin1 = env["anon"], env["login"]("admin1")
    anon.post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})
    sara_id = next(u for u in admin1.get("/api/users").json() if u["email"] == "sara@hemomw.com")["id"]
    assert admin1.patch(f"/api/users/{sara_id}", json={"password": "Admin-set-pass-1"}).status_code == 200
    assert "password_reset_completed" in actions(env)
    kinds = [n.kind for n in rows(env, Notification)]
    assert kinds == ["password_reset_requested", "password_reset_completed"]

    sara = TestClient(app)
    sara.post("/api/auth/login", json={"email": "sara@hemomw.com", "password": "Admin-set-pass-1"})
    sara.post("/api/auth/change-password", json={"current_password": "Admin-set-pass-1", "new_password": NEW})
    assert [n.kind for n in rows(env, Notification)][-1] == "password_changed"
    assert len(env["webhooks"]) == 3
    everything = json.dumps(env["webhooks"]) + "".join(m.as_string() for m in FakeSMTP.sent)
    everything += json.dumps([n.message for n in rows(env, Notification)])
    assert "Admin-set-pass-1" not in everything and NEW not in everything


def test_in_app_notifications_are_admin_only_with_per_admin_read_state(env):
    env["anon"].post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})
    sara, admin1, admin2 = env["login"]("sara"), env["login"]("admin1"), env["login"]("admin2")
    assert sara.get("/api/notifications").status_code == 403
    assert env["anon"].get("/api/notifications").status_code == 401
    data = admin1.get("/api/notifications").json()
    assert data["unread"] == 1 and data["items"][0]["read"] is False
    assert data["items"][0]["email_status"] == "sent"
    nid = data["items"][0]["id"]
    assert admin1.post(f"/api/notifications/{nid}/read").status_code == 204
    assert admin1.get("/api/notifications").json()["unread"] == 0
    assert admin2.get("/api/notifications").json()["unread"] == 1  
    admin2.post("/api/notifications/read-all")
    assert admin2.get("/api/notifications").json()["unread"] == 0
    assert admin1.post("/api/notifications/9999/read").status_code == 404


def test_delivery_failure_is_recorded_and_never_breaks_the_request(env):
    FakeSMTP.fail = True
    res = env["anon"].post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})
    assert res.status_code == 202
    n = rows(env, Notification)[0]
    assert n.email_status.startswith("failed: ConnectionRefusedError")
    assert n.webhook_status == "sent"           
    admin = env["login"]("admin1")
    assert admin.get("/api/notifications").json()["unread"] == 1   


def test_unconfigured_channels_are_skipped(env, monkeypatch):
    monkeypatch.setattr(settings, "smtp_host", None)
    monkeypatch.setattr(settings, "notify_webhook_url", None)
    env["anon"].post("/api/auth/forgot-password", json={"email": "sara@hemomw.com"})
    n = rows(env, Notification)[0]
    assert (n.email_status, n.webhook_status) == ("skipped", "skipped")
