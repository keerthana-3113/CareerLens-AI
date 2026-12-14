"""
Lightweight authentication for CareerLens AI.
Users are stored in data/users.json (hashed passwords, PBKDF2-SHA256).
No external auth library required — uses stdlib hashlib only.
"""

import hashlib
import hmac
import json
import os
import time
import uuid
from typing import Dict, Optional, Tuple

_DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
_USERS_FILE = os.path.join(_DATA_DIR, "users.json")

# ── PBKDF2 helpers ────────────────────────────────────────────────────────────

def _hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    """Return (salt, hashed) using PBKDF2-SHA256 with 260 000 iterations."""
    if salt is None:
        salt = uuid.uuid4().hex
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        260_000,
    )
    return salt, dk.hex()


def _verify_password(password: str, salt: str, stored_hash: str) -> bool:
    _, candidate = _hash_password(password, salt)
    return hmac.compare_digest(candidate, stored_hash)


# ── User store ────────────────────────────────────────────────────────────────

def _load_users() -> Dict:
    if not os.path.exists(_USERS_FILE):
        return {}
    with open(_USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_users(users: Dict) -> None:
    os.makedirs(_DATA_DIR, exist_ok=True)
    with open(_USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def _ensure_demo_accounts():
    """Create demo accounts if the file doesn't exist yet."""
    if os.path.exists(_USERS_FILE):
        return
    demos = [
        ("demo",    "demo123",    "Demo User",    "demo@careerlens.ai"),
        ("admin",   "admin123",   "Admin",         "admin@careerlens.ai"),
        ("student", "student123", "Student User",  "student@careerlens.ai"),
    ]
    users = {}
    for username, password, name, email in demos:
        salt, hashed = _hash_password(password)
        users[username] = {
            "name": name,
            "email": email,
            "salt": salt,
            "hash": hashed,
            "created_at": time.time(),
        }
    _save_users(users)


_ensure_demo_accounts()


# ── Public API ────────────────────────────────────────────────────────────────

def login(username: str, password: str) -> Tuple[bool, Optional[Dict]]:
    """
    Attempt login.
    Returns (True, user_dict) on success, (False, None) on failure.
    """
    users = _load_users()
    username = username.strip().lower()
    if username not in users:
        return False, None
    user = users[username]
    if _verify_password(password, user["salt"], user["hash"]):
        return True, {"username": username, "name": user["name"], "email": user["email"]}
    return False, None


def register(username: str, password: str, name: str, email: str) -> Tuple[bool, str]:
    """
    Register a new user.
    Returns (True, "ok") or (False, reason_string).
    """
    username = username.strip().lower()
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    users = _load_users()
    if username in users:
        return False, "Username already taken."
    salt, hashed = _hash_password(password)
    users[username] = {
        "name": name.strip() or username,
        "email": email.strip(),
        "salt": salt,
        "hash": hashed,
        "created_at": time.time(),
    }
    _save_users(users)
    return True, "ok"
