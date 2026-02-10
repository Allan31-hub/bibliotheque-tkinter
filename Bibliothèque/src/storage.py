
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List

from .models import User, Book, Copy, Loan


DEFAULT_DB_PATH = Path("data/db.json")


def default_db() -> Dict[str, Any]:
    return {
        "users": [],
        "books": [],
        "copies": [],
        "loans": [],
        "penalties": [],
        "reservations": [],
    }


def seed_demo_data(data: Dict[str, Any]) -> None:
    books = [
        Book("B001", "1984", "George Orwell", "Roman"),
        Book("B002", "Le Petit Prince", "Antoine de Saint-Exupéry", "Jeunesse"),
        Book("B003", "Python pour les nuls", "A. Auteur", "Informatique"),
        Book("B004", "Dune", "Frank Herbert", "Science-fiction"),
    ]
    data["books"] = [b.to_dict() for b in books]

    copies = [
        Copy("C001", "B001", "disponible"),
        Copy("C002", "B001", "disponible"),
        Copy("C003", "B001", "emprunte"),
        Copy("C004", "B002", "emprunte"),
        Copy("C005", "B002", "emprunte"),
        Copy("C006", "B003", "disponible"),
        Copy("C007", "B003", "disponible"),
        Copy("C008", "B003", "disponible"),
        Copy("C009", "B003", "disponible"),
        Copy("C010", "B003", "disponible"),
        Copy("C011", "B004", "disponible"),
        Copy("C012", "B004", "emprunte"),
        Copy("C013", "B004", "emprunte"),
        Copy("C014", "B004", "emprunte"),
    ]
    data["copies"] = [c.to_dict() for c in copies]


def ensure_db_file(path: Path = DEFAULT_DB_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        data = default_db()
        seed_demo_data(data)
        save_db(data, path)


def load_db(path: Path = DEFAULT_DB_PATH) -> Dict[str, Any]:
    ensure_db_file(path)
    raw = json.loads(path.read_text(encoding="utf-8"))

    base = default_db()
    base.update(raw)

    if "penalties" not in base:
        base["penalties"] = []
    if "reservations" not in base:
        base["reservations"] = []

    return base


def save_db(data: Dict[str, Any], path: Path = DEFAULT_DB_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def get_users(data: Dict[str, Any]) -> List[User]:
    return [User.from_dict(u) for u in data.get("users", [])]


def set_users(data: Dict[str, Any], users: List[User]) -> None:
    data["users"] = [u.to_dict() for u in users]
