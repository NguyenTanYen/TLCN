import time, uuid

import jwt
import pytest
from urllib.parse import parse_qs, urlparse

from app.config import settings

SECRET = "k" * 64


@pytest.fixture(autouse=True)
def sso_config(monkeypatch):
    monkeypatch.setattr(settings, "moodle_sso_secret", SECRET)
    monkeypatch.setattr(settings, "moodle_url", "http://moodle.test")


def ticket(sub, role="teacher", secret=SECRET, **kw):
    now = int(time.time())
    claims = {"iss": "http://moodle.test", "aud": "clo-analytics", "sub": sub, "uid": 5, "idnumber": "", "email": "",
              "name": sub, "role": role, "courseid": 0, "iat": now, "exp": now + 120, "jti": uuid.uuid4().hex, **kw}
    return jwt.encode(claims, secret, algorithm="HS256")


def test_teacher_sso_and_replay(client):
    t = ticket("gv.son")
    r = client.get("/api/auth/moodle-sso", params={"token": t})
    assert r.status_code == 200 and "tlcn_token" in r.text and "gv.son" in r.text
    assert client.get("/api/auth/moodle-sso", params={"token": t}).status_code == 403


def test_sso_rejects_bad_tickets(client):
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("gv.son", secret="x" * 64)}).status_code == 403
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("gv.son", exp=int(time.time()) - 600)}).status_code == 403
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("gv.son", iss="http://evil")}).status_code == 403


def test_sso_never_escalates(client):
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("22130001", role="student")}).status_code == 403
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("admin", role="teacher")}).status_code == 403
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("admin", role="admin")}).status_code == 200
    r = client.get("/api/auth/moodle-sso", params={"token": ticket("gv.khongco")})
    assert r.status_code == 403 and "chưa được bộ môn khai báo" in r.text


def test_sso_provisions_declared_lecturer(client):
    r = client.get("/api/auth/moodle-sso", params={"token": ticket("chau.ltm", idnumber="GV002")})
    assert r.status_code == 200 and "Lê Thị Minh Châu" in r.text
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("chau.ltm", idnumber="GV002")}).status_code == 200


def test_sso_sang_moodle_cap_ve_dung_tai_khoan(client, monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, "moodle_url", "http://moodle.test")
    assert client.post("/api/auth/moodle-ticket", json={"next": "/"}).status_code in (401, 403)
    tok = client.post("/api/auth/login", json={"username": "gv.son", "password": "Gv@123456"}).json()["access_token"]
    r = client.post("/api/auth/moodle-ticket", json={"next": "/course/view.php?id=5"}, headers={"Authorization": f"Bearer {tok}"})
    assert r.status_code == 200 and r.json()["sso"] is True
    q = parse_qs(urlparse(r.json()["url"]).query)
    assert r.json()["url"].startswith("http://moodle.test/local/clo/sso_in.php?token=")
    assert q["next"] == ["/course/view.php?id=5"]
    c = jwt.decode(q["token"][0], SECRET, algorithms=["HS256"], audience="moodle-clo")
    assert c["sub"] == "gv.son" and c["role"] == "teacher" and c["exp"] - c["iat"] == 120
    r2 = client.post("/api/auth/moodle-ticket", json={"next": "//evil.com"}, headers={"Authorization": f"Bearer {tok}"})
    assert parse_qs(urlparse(r2.json()["url"]).query)["next"] == ["/"]
    ta = client.post("/api/auth/login", json={"username": "admin", "password": "Admin@123"}).json()["access_token"]
    ra = client.post("/api/auth/moodle-ticket", json={"next": "/"}, headers={"Authorization": f"Bearer {ta}"})
    assert jwt.decode(parse_qs(urlparse(ra.json()["url"]).query)["token"][0], SECRET, algorithms=["HS256"], audience="moodle-clo")["role"] == "admin"


def test_admin_edits_lecturer_credentials_without_changing_moodle_identity(client, admin, gv):
    created = client.post("/api/lecturer-accounts", headers=admin,
                          json={"lecturer_code": "SSOEDIT", "full_name": "Giảng viên kiểm thử"})
    assert created.status_code == 201
    original = created.json()
    endpoint = f"/api/lecturer-accounts/{original['id']}/credentials"
    new_password = "MatKhauThu928"
    assert client.patch(endpoint, headers=gv, json={"password": new_password}).status_code == 403
    assert client.patch(endpoint, headers=admin, json={"username": "admin", "password": new_password}).status_code == 409
    assert client.post("/api/auth/login", json={"username": "ssoedit", "password": original["password"]}).status_code == 200
    assert client.patch(endpoint, headers=admin, json={"password": "short"}).status_code == 422
    changed = client.patch(endpoint, headers=admin, json={"username": " SSO.EDIT ", "password": new_password})
    assert changed.status_code == 200 and changed.json() == {"username": "sso.edit"}

    assert client.post("/api/auth/login", json={"username": "ssoedit", "password": new_password}).status_code == 401
    assert client.post("/api/auth/login", json={"username": "sso.edit", "password": original["password"]}).status_code == 401
    signed_in = client.post("/api/auth/login", json={"username": "sso.edit", "password": new_password})
    assert signed_in.status_code == 200
    headers = {"Authorization": f"Bearer {signed_in.json()['access_token']}"}
    outgoing = client.post("/api/auth/moodle-ticket", json={"next": "/"}, headers=headers)
    token = parse_qs(urlparse(outgoing.json()["url"]).query)["token"][0]
    assert jwt.decode(token, SECRET, algorithms=["HS256"], audience="moodle-clo")["sub"] == "ssoedit"
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("ssoedit")}).status_code == 200
    assert client.get("/api/auth/moodle-sso", params={"token": ticket("sso.edit")}).status_code == 403
