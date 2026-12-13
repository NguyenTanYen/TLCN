import contextlib, io, os
from urllib.parse import unquote, urlsplit, urlunsplit

TEST_DB_NAME = "assessment_test"
os.environ["MOODLE_DB_NAME"] = "moodle_sim"
os.environ["DEMO_MODE"] = "false"
os.environ["RAG_VLM_MODEL"] = ""
os.environ["RAG_LLM_MODEL"] = ""
_env = os.path.join(os.path.dirname(__file__), "..", "cau_hinh.env")
_base = os.environ.get("TEST_DATABASE_URL") or os.environ.get("DATABASE_URL", "")
if not _base and os.path.exists(_env):
    _lines = [_l.strip() for _l in open(_env, encoding="utf-8")]
    for _key in ("DATABASE_ADMIN_URL=", "DATABASE_URL="):
        _hit = [_l.split("=", 1)[1].strip() for _l in _lines if _l.startswith(_key) and _l.split("=", 1)[1].strip()]
        if _hit:
            _base = _hit[0]
            break
if not _base:
    _base = "mysql+pymysql://root:@127.0.0.1:3306/" + TEST_DB_NAME + "?charset=utf8mb4"
_parts = urlsplit(_base)
os.environ["DATABASE_URL"] = urlunsplit(_parts._replace(path="/" + TEST_DB_NAME))

import pytest
from fastapi.testclient import TestClient

from app import cli
from app.config import settings
from app.main import app

assert settings.app_db_name == TEST_DB_NAME, "Kiểm thử chỉ được chạy trên CSDL riêng " + TEST_DB_NAME


@pytest.fixture(scope="session", autouse=True)
def fresh_database():
    import pymysql
    _u = urlsplit(os.environ["DATABASE_URL"])
    _lock = pymysql.connect(host=_u.hostname, port=_u.port or 3306, user=unquote(_u.username or ""), password=unquote(_u.password or ""), autocommit=True)
    _cur = _lock.cursor()
    _cur.execute("SELECT GET_LOCK('assessment_test_session', 0)")
    if _cur.fetchone()[0] != 1:
        _lock.close()
        pytest.exit("Đang có một lượt kiểm thử khác dùng CSDL " + TEST_DB_NAME + ". Đợi lượt đó chạy xong rồi chạy lại.", returncode=3)
    with contextlib.redirect_stdout(io.StringIO()):
        cli.init_db(); cli.seed_demo(); cli.simulate_moodle()
    yield
    _lock.close()


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


def _login(client, u, p):
    r = client.post("/api/auth/login", json={"username": u, "password": p})
    assert r.status_code == 200, r.text
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture(scope="session")
def gv(client):
    return _login(client, "gv.son", "Gv@123456")


@pytest.fixture(scope="session")
def gv_other(client):
    return _login(client, "gv.binh", "Gv@123456")


@pytest.fixture(scope="session")
def admin(client):
    return _login(client, "admin", "Admin@123")
