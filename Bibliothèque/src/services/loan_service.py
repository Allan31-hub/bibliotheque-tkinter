
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from ..models import Loan, User, Penalty
from ..storage import load_db, save_db


@dataclass
class ServiceResult:
    ok: bool
    message: str


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S%f')}"


class LoanService:
    PENALTY_PER_DAY = 0.50
    PENALTY_LOST = 15.00
    PENALTY_DAMAGED = 5.00

    def get_active_loan_for_user(self, user: User) -> Optional[Loan]:
        db = load_db()
        for l in db.get("loans", []):
            if l.get("username") == user.username and (l.get("returned_at") in (None, "", "null")):
                return Loan.from_dict(l)
        return None

    def _copy_book_id(self, db: dict, copy_id: str) -> Optional[str]:
        for c in db.get("copies", []):
            if c.get("copy_id") == copy_id:
                return c.get("book_id")
        return None

    def _assign_fifo_reservation_if_any(self, db: dict, book_id: str, copy_id: str) -> Optional[str]:

        reservations = db.get("reservations", [])
        copies = db.get("copies", [])

        waiting = [r for r in reservations if r.get("book_id") == book_id and r.get("status") == "en_attente"]
        if not waiting:
            return None

        waiting.sort(key=lambda r: r.get("created_at", ""))  # FIFO

        chosen_id = waiting[0].get("reservation_id")
        chosen_username = waiting[0].get("username")

        for r in reservations:
            if r.get("reservation_id") == chosen_id:
                r["status"] = "prete"
                r["ready_copy_id"] = copy_id
                break

        for c in copies:
            if c.get("copy_id") == copy_id:
                c["status"] = "reserve"
                break

        db["reservations"] = reservations
        db["copies"] = copies
        return chosen_username

    def return_loan(self, user: User) -> ServiceResult:
        db = load_db()
        loans = db.get("loans", [])
        copies = db.get("copies", [])
        penalties = db.get("penalties", [])

        active_idx = None
        active_loan = None
        for i, l in enumerate(loans):
            if l.get("username") == user.username and (l.get("returned_at") in (None, "", "null")):
                active_idx = i
                active_loan = l
                break

        if active_idx is None or not active_loan:
            return ServiceResult(False, "Aucun emprunt actif à retourner.")

        returned_at = now_iso()
        loans[active_idx]["returned_at"] = returned_at

        copy_id = active_loan.get("copy_id")

        copy_found = False
        for c in copies:
            if c.get("copy_id") == copy_id:
                c["status"] = "disponible"
                copy_found = True
                break

        #retard =penalité
        late_days = 0
        try:
            due_dt = datetime.fromisoformat(active_loan["due_at"])
            ret_dt = datetime.fromisoformat(returned_at)
            late_days = (ret_dt.date() - due_dt.date()).days
        except Exception:
            late_days = 0

        amount = 0.0
        if late_days > 0:
            amount = round(late_days * self.PENALTY_PER_DAY, 2)
            penalties.append(
                Penalty(
                    penalty_id=make_id("P"),
                    username=user.username,
                    amount=amount,
                    reason=f"Retard de {late_days} jour(s) sur retour (0,50€/jour).",
                    created_at=returned_at,
                    is_paid=False,
                    paid_at=None,
                ).to_dict()
            )

        assigned_to = None
        if copy_found and copy_id:
            book_id = self._copy_book_id(db, copy_id)
            if book_id:
                assigned_to = self._assign_fifo_reservation_if_any(db, book_id, copy_id)

        db["loans"] = loans
        db["copies"] = copies
        db["penalties"] = penalties
        save_db(db)

        if not copy_found:
            return ServiceResult(True, "Retour enregistré, mais exemplaire introuvable (incohérence DB).")

        msg = "Livre retourné avec succès."
        if late_days > 0:
            msg += f" Pénalité créée : {amount:.2f}€ ({late_days} jour(s) de retard)."
        if assigned_to:
            msg += f" L'exemplaire a été réservé pour {assigned_to} (FIFO)."
        return ServiceResult(True, msg)

    def declare_lost(self, user: User) -> ServiceResult:
        db = load_db()
        loans = db.get("loans", [])
        copies = db.get("copies", [])
        penalties = db.get("penalties", [])

        active_idx = None
        active_loan = None
        for i, l in enumerate(loans):
            if l.get("username") == user.username and (l.get("returned_at") in (None, "", "null")):
                active_idx = i
                active_loan = l
                break

        if active_idx is None or not active_loan:
            return ServiceResult(False, "Aucun emprunt actif.")

        ts = now_iso()
        loans[active_idx]["returned_at"] = ts  # on clôture

        copy_id = active_loan.get("copy_id")
        if copy_id:
            for c in copies:
                if c.get("copy_id") == copy_id:
                    c["status"] = "perdu"
                    break

        penalties.append(
            Penalty(
                penalty_id=make_id("P"),
                username=user.username,
                amount=self.PENALTY_LOST,
                reason="Déclaration de perte d'un exemplaire.",
                created_at=ts,
                is_paid=False,
                paid_at=None,
            ).to_dict()
        )

        db["loans"] = loans
        db["copies"] = copies
        db["penalties"] = penalties
        save_db(db)

        return ServiceResult(True, f"Exemplaire déclaré perdu. Pénalité créée : {self.PENALTY_LOST:.2f}€.")

    def declare_damaged(self, user: User) -> ServiceResult:
        db = load_db()
        loans = db.get("loans", [])
        copies = db.get("copies", [])
        penalties = db.get("penalties", [])

        active_idx = None
        active_loan = None
        for i, l in enumerate(loans):
            if l.get("username") == user.username and (l.get("returned_at") in (None, "", "null")):
                active_idx = i
                active_loan = l
                break

        if active_idx is None or not active_loan:
            return ServiceResult(False, "Aucun emprunt actif.")

        ts = now_iso()
        loans[active_idx]["returned_at"] = ts  # on clôture

        copy_id = active_loan.get("copy_id")
        if copy_id:
            for c in copies:
                if c.get("copy_id") == copy_id:
                    c["status"] = "endommage"
                    break

        penalties.append(
            Penalty(
                penalty_id=make_id("P"),
                username=user.username,
                amount=self.PENALTY_DAMAGED,
                reason="Déclaration d'endommagement d'un exemplaire.",
                created_at=ts,
                is_paid=False,
                paid_at=None,
            ).to_dict()
        )

        db["loans"] = loans
        db["copies"] = copies
        db["penalties"] = penalties
        save_db(db)

        return ServiceResult(True, f"Exemplaire déclaré endommagé. Pénalité créée : {self.PENALTY_DAMAGED:.2f}€.")
