
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Tuple

from ..models import Reservation, User
from ..storage import load_db, save_db


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}{datetime.now().strftime('%Y%m%d%H%M%S%f')}"


@dataclass
class ServiceResult:
    ok: bool
    message: str


class ReservationService:
    ACTIVE_STATUSES = ("en_attente", "prete")

    def list_all(self) -> List[Reservation]:
        db = load_db()
        return [Reservation.from_dict(r) for r in db.get("reservations", [])]

    def list_for_user(self, user: User) -> List[Reservation]:
        db = load_db()
        return [Reservation.from_dict(r) for r in db.get("reservations", []) if r.get("username") == user.username]

    def get_ready_for_user(self, user: User) -> Optional[Reservation]:
        db = load_db()
        for r in db.get("reservations", []):
            if r.get("username") == user.username and r.get("status") == "prete":
                return Reservation.from_dict(r)
        return None

    def get_active_for_user_book(self, user: User, book_id: str) -> Optional[Reservation]:
        db = load_db()
        for r in db.get("reservations", []):
            if r.get("username") == user.username and r.get("book_id") == book_id and r.get("status") in self.ACTIVE_STATUSES:
                return Reservation.from_dict(r)
        return None

    def queue_position(self, user: User, book_id: str) -> Optional[int]:

        #Si l'utilisateur n'est pas en attente (pas de réservation ou deja 'prete') -> renvoie None.

        db = load_db()
        waiting = [r for r in db.get("reservations", []) if r.get("book_id") == book_id and r.get("status") == "en_attente"]
        waiting.sort(key=lambda r: r.get("created_at", ""))

        for idx, r in enumerate(waiting, start=1):
            if r.get("username") == user.username:
                return idx
        return None

    def create(self, user: User, book_id: str) -> ServiceResult:
        db = load_db()
        reservations = db.get("reservations", [])

        #Empêcher doublon actif (en attente ou prete) pour meme livre
        for r in reservations:
            if r.get("username") == user.username and r.get("book_id") == book_id and r.get("status") in self.ACTIVE_STATUSES:
                return ServiceResult(False, "Tu as déjà une réservation active pour ce livre.")

        reservations.append(
            Reservation(
                reservation_id=make_id("R"),
                username=user.username,
                book_id=book_id,
                created_at=now_iso(),
                status="en_attente",
                ready_copy_id=None,
            ).to_dict()
        )

        db["reservations"] = reservations
        save_db(db)
        return ServiceResult(True, "Réservation enregistrée (FIFO).")

    def cancel(self, user: User, reservation_id: str) -> ServiceResult:
        db = load_db()
        reservations = db.get("reservations", [])

        for r in reservations:
            if r.get("reservation_id") == reservation_id and r.get("username") == user.username:
                if r.get("status") == "en_attente":
                    r["status"] = "annulee"
                    db["reservations"] = reservations
                    save_db(db)
                    return ServiceResult(True, "Réservation annulée.")
                if r.get("status") == "prete":
                    #Pour V1 -> autorise aussi annuler une 'prete' -> (libère l'exemplaire)
                    copy_id = r.get("ready_copy_id")
                    r["status"] = "annulee"
                    r["ready_copy_id"] = None

                    #libérer l'exemplaire si possible
                    if copy_id:
                        for c in db.get("copies", []):
                            if c.get("copy_id") == copy_id and c.get("status") == "reserve":
                                c["status"] = "disponible"
                                break

                    db["reservations"] = reservations
                    save_db(db)
                    return ServiceResult(True, "Réservation prête annulée (exemplaire libéré).")

                return ServiceResult(False, "Cette réservation ne peut pas être annulée.")

        return ServiceResult(False, "Réservation introuvable.")
