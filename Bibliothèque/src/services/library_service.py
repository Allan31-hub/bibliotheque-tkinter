
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from ..models import User, Loan, Reservation
from ..storage import load_db, save_db


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def add_days_iso(iso_dt: str, days: int) -> str:
    dt = datetime.fromisoformat(iso_dt)
    return (dt + timedelta(days=days)).replace(microsecond=0).isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S%f')}"


@dataclass
class ServiceResult:
    ok: bool
    message: str


class LibraryService:
    LOAN_DAYS_DEFAULT = 14

    def _has_unpaid_penalty(self, username: str) -> bool:
        db = load_db()
        return any(p.get("username") == username and not bool(p.get("is_paid", False)) for p in db.get("penalties", []))

    def _has_active_loan(self, username: str) -> bool:
        db = load_db()
        return any(l.get("username") == username and l.get("returned_at") in (None, "", "null") for l in db.get("loans", []))

    def borrow_book(self, user: User, book_id: str) -> ServiceResult:

        #Emprunt direct si exemplaire disponible. si pas dispo ya un message qui invite à réserver

        db = load_db()
        loans = db.get("loans", [])
        copies = db.get("copies", [])
        penalties = db.get("penalties", [])

        #bloqué si pénalité non payée
        if any(p.get("username") == user.username and not bool(p.get("is_paid", False)) for p in penalties):
            return ServiceResult(False, "Emprunt bloqué : pénalité non payée. Va dans 'Pénalités'.")

        #emprunt actif max
        if any(l.get("username") == user.username and l.get("returned_at") in (None, "", "null") for l in loans):
            return ServiceResult(False, "Tu as déjà un emprunt en cours. Retourne-le avant d'emprunter à nouveau.")

        #Trouver un exemplaire dispo
        available_copy = next((c for c in copies if c.get("book_id") == book_id and c.get("status") == "disponible"), None)
        if not available_copy:
            return ServiceResult(False, "Aucun exemplaire disponible. Tu peux le réserver (FIFO).")

        borrowed_at = now_iso()
        due_at = add_days_iso(borrowed_at, self.LOAN_DAYS_DEFAULT)

        loan = Loan(
            loan_id=make_id("L"),
            username=user.username,
            copy_id=available_copy["copy_id"],
            borrowed_at=borrowed_at,
            due_at=due_at,
            returned_at=None,
        )

        loans.append(loan.to_dict())
        available_copy["status"] = "emprunte"

        db["loans"] = loans
        db["copies"] = copies
        save_db(db)

        return ServiceResult(True, f"Emprunt validé (retour prévu le {due_at[:10]}).")

    def borrow_ready_reservation(self, user: User) -> ServiceResult:

        db = load_db()

        if self._has_unpaid_penalty(user.username):
            return ServiceResult(False, "Emprunt bloqué : pénalité non payée. Va dans 'Pénalités'.")

        if self._has_active_loan(user.username):
            return ServiceResult(False, "Tu as déjà un emprunt en cours. Retourne-le avant d'emprunter à nouveau.")

        reservations = db.get("reservations", [])
        copies = db.get("copies", [])
        loans = db.get("loans", [])

        ready_res: Optional[dict] = None
        ready_idx: Optional[int] = None
        for i, r in enumerate(reservations):
            if r.get("username") == user.username and r.get("status") == "prete" and r.get("ready_copy_id"):
                ready_res = r
                ready_idx = i
                break

        if ready_res is None or ready_idx is None:
            return ServiceResult(False, "Aucune réservation prête à emprunter.")

        copy_id = ready_res["ready_copy_id"]

        copy = next((c for c in copies if c.get("copy_id") == copy_id), None)
        if not copy:
            return ServiceResult(False, "Exemplaire réservé introuvable (incohérence DB).")
        if copy.get("status") != "reserve":
            return ServiceResult(False, "Exemplaire non marqué 'reserve' (incohérence DB).")

        borrowed_at = now_iso()
        due_at = add_days_iso(borrowed_at, self.LOAN_DAYS_DEFAULT)

        loan = Loan(
            loan_id=make_id("L"),
            username=user.username,
            copy_id=copy_id,
            borrowed_at=borrowed_at,
            due_at=due_at,
            returned_at=None,
        )

        loans.append(loan.to_dict())

        #réservation
        reservations[ready_idx]["status"] = "consommee"

        #Passer exemplaire en emprunté
        copy["status"] = "emprunte"

        db["loans"] = loans
        db["reservations"] = reservations
        db["copies"] = copies
        save_db(db)

        return ServiceResult(True, f"Réservation utilisée : emprunt validé (retour prévu le {due_at[:10]}).")
