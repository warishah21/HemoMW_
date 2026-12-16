import os

os.environ["DATABASE_URL"] = "sqlite://"  
os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import Base, get_db
from app.main import app
from app.models import User
from app.security import COOKIE_NAME, password_hasher

LOGIN = {"email": "admin@hemomw.com", "password": "Correct-pass-1"}


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        db.add(User(full_name="Admin", email=LOGIN["email"], role="admin",password_hash=password_hasher.hash(LOGIN["password"])))
        db.commit()

    def override():
        with Session() as db:
            yield db

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_login_and_me(client):
    res = client.post("/api/auth/login", json=LOGIN)
    assert res.status_code == 200
    assert "password_hash" not in res.json()
    assert "httponly" in res.headers["set-cookie"].lower()
    assert client.get("/api/auth/me").json()["role"] == "admin"


def test_bad_credentials_look_the_same(client):
    wrong = client.post("/api/auth/login", json={**LOGIN, "password": "nope"})
    unknown = client.post("/api/auth/login",json={"email": "x@hemomw.com", "password": "nope"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_me_requires_login(client):
    assert client.get("/api/auth/me").status_code == 401


def test_lockout(client):
    for _ in range(5):
        client.post("/api/auth/login", json={**LOGIN, "password": "nope"})
    assert client.post("/api/auth/login", json=LOGIN).status_code == 429


def test_logout_revokes_the_token(client):
    client.post("/api/auth/login", json=LOGIN)
    token = client.cookies[COOKIE_NAME]
    assert client.post("/api/auth/logout").status_code == 204
    client.cookies.set(COOKIE_NAME, token)  
    assert client.get("/api/auth/me").status_code == 401


STAFF = {"full_name": "Sara", "email": "Sara@hemomw.com","password": "Staff-pass-123"}


def test_admin_creates_staff_who_can_log_in_but_not_manage_users(client):
    client.post("/api/auth/login", json=LOGIN)
    res = client.post("/api/users", json=STAFF)
    assert res.status_code == 201
    assert client.post("/api/users", json=STAFF).status_code == 409  
    client.post("/api/auth/logout")

    ok = client.post("/api/auth/login",json={"email": "sara@hemomw.com", "password": STAFF["password"]})
    assert ok.status_code == 200 and ok.json()["role"] == "staff"
    assert client.get("/api/users").status_code == 403
    assert client.post("/api/users", json={**STAFF, "email": "x@y.com"}).status_code == 403


def test_logged_out_cannot_list_users(client):
    assert client.get("/api/users").status_code == 401


def test_unregistered_email_cannot_log_in(client):
    res = client.post("/api/auth/login",json={"email": "random@hemomw.com", "password": "Whatever-123"})
    assert res.status_code == 401


def test_disable_and_reset_password(client):
    client.post("/api/auth/login", json=LOGIN)
    sara = client.post("/api/users", json=STAFF).json()
    me = client.get("/api/auth/me").json()
    assert client.patch(f"/api/users/{me['id']}", json={"is_active": False}).status_code == 403

    client.patch(f"/api/users/{sara['id']}", json={"is_active": False})
    client.post("/api/auth/logout")
    creds = {"email": "sara@hemomw.com", "password": STAFF["password"]}
    assert client.post("/api/auth/login", json=creds).status_code == 401  

    client.post("/api/auth/login", json=LOGIN)
    client.patch(f"/api/users/{sara['id']}",
                 json={"is_active": True, "password": "New-pass-4567"})
    client.post("/api/auth/logout")
    assert client.post("/api/auth/login", json=creds).status_code == 401  
    creds["password"] = "New-pass-4567"
    assert client.post("/api/auth/login", json=creds).status_code == 200


def test_api_cannot_create_or_promote_admins(client):
    client.post("/api/auth/login", json=LOGIN)
    assert client.post("/api/users", json={**STAFF, "role": "admin"}).status_code == 422
    sara = client.post("/api/users", json=STAFF).json()
    assert sara["role"] == "staff"
    assert client.patch(f"/api/users/{sara['id']}", json={"role": "admin"}).status_code == 422


def test_admin_edits_staff_details(client):
    client.post("/api/auth/login", json=LOGIN)
    sara = client.post("/api/users", json=STAFF).json()
    other = client.post("/api/users", json={**STAFF, "email": "omar@hemomw.com"}).json()
    res = client.patch(f"/api/users/{sara['id']}",json={"full_name": "Sara Khan", "email": "Sara.Khan@hemomw.com"})
    assert res.status_code == 200
    assert res.json()["email"] == "sara.khan@hemomw.com"
    assert res.json()["full_name"] == "Sara Khan"
    clash = client.patch(f"/api/users/{other['id']}", json={"email": "sara.khan@hemomw.com"})
    assert clash.status_code == 409


def _forgot(client, email):
    return client.post("/api/auth/forgot-password", json={"email": email})


def test_forgot_password_flow(client):
    client.post("/api/auth/login", json=LOGIN)
    sara = client.post("/api/users", json=STAFF).json()
    client.post("/api/auth/logout")

    answers = [_forgot(client, e) for e in
               ("sara@hemomw.com", "admin@hemomw.com", "nobody@hemomw.com")]
    assert all(a.status_code == 202 for a in answers)
    assert answers[0].json() == answers[1].json() == answers[2].json()
    _forgot(client, "sara@hemomw.com") 

    client.post("/api/auth/login", json=LOGIN)
    rows = client.get("/api/users").json()
    flags = {r["email"]: r["reset_requested"] for r in rows}
    assert flags == {"admin@hemomw.com": False, "sara@hemomw.com": True}

    client.patch(f"/api/users/{sara['id']}", json={"password": "Fresh-pass-789"})
    rows = client.get("/api/users").json()
    assert not any(r["reset_requested"] for r in rows) 
