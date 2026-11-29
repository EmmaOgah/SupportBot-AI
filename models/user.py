from datetime import datetime, timedelta

from flask import current_app
from werkzeug.security import check_password_hash, generate_password_hash

from database import execute, query_one


def create_user(full_name: str, email: str, password: str, role: str = "customer") -> int:
    return execute(
        "INSERT INTO users (full_name, email, password_hash, role) VALUES (%s, %s, %s, %s)",
        (full_name, email.lower(), generate_password_hash(password, method="pbkdf2:sha256:600000"), role),
    )


def get_user_by_email(email: str):
    return query_one("SELECT * FROM users WHERE email = %s", (email.lower(),))


def get_user_by_id(user_id: int):
    return query_one("SELECT * FROM users WHERE id = %s", (user_id,))


def list_users():
    return execute and None  # placeholder removed below


def fetch_users():
    from database import query_all

    return query_all(
        "SELECT id, full_name, email, role, is_active, last_login, created_at "
        "FROM users ORDER BY id DESC"
    )


def is_locked(user) -> bool:
    return user["locked_until"] is not None and user["locked_until"] > datetime.now()


def register_failed_attempt(user) -> None:
    attempts = user["failed_attempts"] + 1
    locked_until = None
    if attempts >= current_app.config["MAX_LOGIN_ATTEMPTS"]:
        locked_until = datetime.now() + timedelta(
            minutes=current_app.config["LOCKOUT_MINUTES"]
        )
        attempts = 0
    execute(
        "UPDATE users SET failed_attempts = %s, locked_until = %s WHERE id = %s",
        (attempts, locked_until, user["id"]),
    )


def register_successful_login(user) -> None:
    execute(
        "UPDATE users SET failed_attempts = 0, locked_until = NULL, last_login = %s "
        "WHERE id = %s",
        (datetime.now(), user["id"]),
    )


def verify_password(user, password: str) -> bool:
    return check_password_hash(user["password_hash"], password)


def set_active(user_id: int, active: bool) -> None:
    execute("UPDATE users SET is_active = %s WHERE id = %s", (1 if active else 0, user_id))


def set_role(user_id: int, role: str) -> None:
    execute("UPDATE users SET role = %s WHERE id = %s", (role, user_id))