
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List

from ..models import User, Penalty
from ..storage import load_db, save_db


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


@dataclass
class ServiceResult:
    ok: bool
    message: str


class PenaltyService:
    def list_penalties(self, user: User) -> List[Penalty]:
        db = load_db()
        return [Penalty.from_dict(p) for p in db.get("penalties", []) if p.get("username") == user.username]

    def has_unpaid(self, user: User) -> bool:
        db = load_db()
        return any(p.get("username") == user.username and not bool(p.get("is_paid", False)) for p in db.get("penalties", []))

    def pay_all(self, user: User) -> ServiceResult:
        db = load_db()
        penalties = db.get("penalties", [])

        changed = 0
        for p in penalties:
            if p.get("username") == user.username and not bool(p.get("is_paid", False)):
                p["is_paid"] = True
                p["paid_at"] = now_iso()
                changed += 1

        db["penalties"] = penalties
        save_db(db)

        if changed == 0:
            return ServiceResult(True, "Aucune pénalité à payer.")
        return ServiceResult(True, f"{changed} pénalité(s) payée(s).")
