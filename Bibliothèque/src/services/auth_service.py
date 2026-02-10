
from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from typing import Optional

from ..models import User
from ..storage import load_db, save_db, get_users, set_users


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def make_password_hash(password: str) -> str:
    salt = os.urandom(16).hex()
    digest = _hash_password(password, salt)
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    return _hash_password(password, salt) == digest


@dataclass
class AuthResult:
    ok: bool
    message: str
    user: Optional[User] = None


class AuthService:
    def ensure_admin_seed(self) -> None:
        db = load_db()
        users = get_users(db)
        if users:
            return
        admin = User(username="admin", password_hash=make_password_hash("admin"), is_admin=True, subscription="VIP")
        users.append(admin)
        set_users(db, users)
        save_db(db)

    def register(self, username: str, password: str, confirm: str, subscription: str = "basique") -> AuthResult:
        username = username.strip()
        if not username:
            return AuthResult(False, "Le nom d'utilisateur est obligatoire.")
        if len(username) < 3:
            return AuthResult(False, "Le nom d'utilisateur doit faire au moins 3 caractères.")
        if not password or not confirm:
            return AuthResult(False, "Le mot de passe est obligatoire.")
        if password != confirm:
            return AuthResult(False, "Les mots de passe ne correspondent pas.")
        if len(password) < 4:
            return AuthResult(False, "Mot de passe trop court (4 caractères minimum).")

        db = load_db()
        users = get_users(db)

        if any(u.username.lower() == username.lower() for u in users):
            return AuthResult(False, "Ce nom d'utilisateur existe déjà.")

        user = User(username=username, password_hash=make_password_hash(password), subscription=subscription)
        users.append(user)
        set_users(db, users)
        save_db(db)

        return AuthResult(True, "Compte créé avec succès.", user)

    def login(self, username: str, password: str) -> AuthResult:
        username = username.strip()
        if not username or not password:
            return AuthResult(False, "Veuillez renseigner le nom d'utilisateur et le mot de passe.")

        db = load_db()
        users = get_users(db)

        user = next((u for u in users if u.username.lower() == username.lower()), None)
        if not user:
            return AuthResult(False, "Utilisateur introuvable.")
        if not verify_password(password, user.password_hash):
            return AuthResult(False, "Mot de passe incorrect.")

        return AuthResult(True, "Connexion réussie.", user)
