"""Simple local login (demo level): passwords are salted + hashed, stored in users.json."""
import hashlib
import hmac
import json
import os
from pathlib import Path

USERS_FILE = Path(__file__).resolve().parent.parent / "users.json"


def _load():
    return json.loads(USERS_FILE.read_text()) if USERS_FILE.exists() else {}


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()


def register(username, password):
    username = username.strip().lower()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    users = _load()
    if username in users:
        return False, "Username already taken."
    salt = os.urandom(16)
    users[username] = {"salt": salt.hex(), "hash": _hash(password, salt)}
    USERS_FILE.write_text(json.dumps(users))
    return True, "Account created. Now log in from the Login tab."


def login(username, password):
    user = _load().get(username.strip().lower())
    if not user:
        return False
    return hmac.compare_digest(user["hash"], _hash(password, bytes.fromhex(user["salt"])))


def change_password(username, old, new):
    username = username.strip().lower()
    if not login(username, old):
        return False, "Current password is wrong."
    if len(new) < 6:
        return False, "New password must be at least 6 characters."
    users = _load()
    salt = os.urandom(16)
    users[username] = {"salt": salt.hex(), "hash": _hash(new, salt)}
    USERS_FILE.write_text(json.dumps(users))
    return True, "Password changed."


def delete_user(username):
    users = _load()
    users.pop(username.strip().lower(), None)
    USERS_FILE.write_text(json.dumps(users))
