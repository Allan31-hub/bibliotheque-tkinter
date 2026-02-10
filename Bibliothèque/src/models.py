
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
from typing import Optional, Dict, Any


def today_iso() -> str:
    return date.today().isoformat()


@dataclass
class User:
    username: str
    password_hash: str
    is_admin: bool = False
    subscription: str = "basique"
    created_at: str = today_iso()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "User":
        return User(
            username=d["username"],
            password_hash=d["password_hash"],
            is_admin=bool(d.get("is_admin", False)),
            subscription=d.get("subscription", "basique"),
            created_at=d.get("created_at", today_iso()),
        )


@dataclass
class Book:
    book_id: str
    title: str
    author: str
    category: str = "Divers"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Book":
        return Book(
            book_id=d["book_id"],
            title=d["title"],
            author=d["author"],
            category=d.get("category", "Divers"),
        )


@dataclass
class Copy:
    copy_id: str
    book_id: str
    status: str = "disponible"  # disponible/emprunte/perdu/endommage/reserve

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Copy":
        return Copy(
            copy_id=d["copy_id"],
            book_id=d["book_id"],
            status=d.get("status", "disponible"),
        )


@dataclass
class Loan:
    loan_id: str
    username: str
    copy_id: str
    borrowed_at: str
    due_at: str
    returned_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Loan":
        return Loan(
            loan_id=d["loan_id"],
            username=d["username"],
            copy_id=d["copy_id"],
            borrowed_at=d["borrowed_at"],
            due_at=d["due_at"],
            returned_at=d.get("returned_at"),
        )


@dataclass
class Penalty:
    penalty_id: str
    username: str
    amount: float
    reason: str
    created_at: str
    is_paid: bool = False
    paid_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Penalty":
        return Penalty(
            penalty_id=d["penalty_id"],
            username=d["username"],
            amount=float(d["amount"]),
            reason=d.get("reason", ""),
            created_at=d["created_at"],
            is_paid=bool(d.get("is_paid", False)),
            paid_at=d.get("paid_at"),
        )


@dataclass
class Reservation:
    reservation_id: str
    username: str
    book_id: str
    created_at: str
    status: str = "en_attente"  #en_attente / prete / annulee / consommee
    ready_copy_id: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Reservation":
        return Reservation(
            reservation_id=d["reservation_id"],
            username=d["username"],
            book_id=d["book_id"],
            created_at=d["created_at"],
            status=d.get("status", "en_attente"),
            ready_copy_id=d.get("ready_copy_id"),
        )
