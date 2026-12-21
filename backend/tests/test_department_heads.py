from sqlalchemy import text

from app.database import engine
from app.migrate import upgrade_schema
from app.security import create_token, hash_password


def test_upgrade_disables_legacy_department_accounts(client):
    password = "Retired-test@1"
    with engine.begin() as conn:
        drop = text("ALTER TABLE users DROP CONSTRAINT ck_users_role" if conn.dialect.is_mariadb
                    else "ALTER TABLE users DROP CHECK ck_users_role")
        conn.execute(drop)
        conn.execute(text("ALTER TABLE users ADD CONSTRAINT ck_users_role CHECK (role IN ('admin','department_head','lecturer','student'))"))
        user_id = conn.execute(text("""INSERT INTO users(username, password_hash, full_name, role, is_active)
            VALUES ('retired-role-test', :pw, 'Tài khoản cũ', 'department_head', 1)"""),
            {"pw": hash_password(password)}).lastrowid
    try:
        headers = {"Authorization": "Bearer " + create_token(user_id, "department_head")}
        assert client.get("/api/auth/me", headers=headers).status_code == 401
        assert client.post("/api/auth/login", json={"username": "retired-role-test", "password": password}).status_code == 403
        upgrade_schema()
        with engine.begin() as conn:
            assert conn.execute(text("SELECT is_active FROM users WHERE id=:id"), {"id": user_id}).scalar_one() == 0
        assert client.post("/api/auth/login", json={"username": "retired-role-test", "password": password}).status_code == 401
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM users WHERE id=:id"), {"id": user_id})
            conn.execute(drop)
            conn.execute(text("ALTER TABLE users ADD CONSTRAINT ck_users_role CHECK (role IN ('admin','lecturer','student'))"))
