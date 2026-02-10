
from __future__ import annotations

from dataclasses import dataclass

from ..storage import load_db, save_db


@dataclass
class ServiceResult:
    ok: bool
    message: str


class AdminService:
    VALID_COPY_STATUS = ("disponible", "emprunte", "reserve", "perdu", "endommage")

    def add_book(self, book_id: str, title: str, author: str, category: str) -> ServiceResult:
        book_id = book_id.strip()
        title = title.strip()
        author = author.strip()
        category = (category or "").strip() or "Divers"

        if not book_id:
            return ServiceResult(False, "ID livre obligatoire (ex: B010).")
        if not title:
            return ServiceResult(False, "Titre obligatoire.")
        if not author:
            return ServiceResult(False, "Auteur obligatoire.")

        db = load_db()
        books = db.get("books", [])

        if any(b.get("book_id") == book_id for b in books):
            return ServiceResult(False, "Un livre avec cet ID existe déjà.")

        books.append({"book_id": book_id, "title": title, "author": author, "category": category})
        db["books"] = books
        save_db(db)
        return ServiceResult(True, "Livre ajouté.")

    def delete_book(self, book_id: str) -> ServiceResult:
        """
        Supprime un livre uniquement si :
        pas d exemplaire qui existe ou tous les exemplaire sont supprimables
        aucune réservation active (enn attente / prete) n'existe pour se livre
        aucun emprunt actif existe sur un exemplaire du livre
        """
        book_id = book_id.strip()
        if not book_id:
            return ServiceResult(False, "ID livre obligatoire.")

        db = load_db()
        books = db.get("books", [])
        copies = db.get("copies", [])
        loans = db.get("loans", [])
        reservations = db.get("reservations", [])

        if not any(b.get("book_id") == book_id for b in books):
            return ServiceResult(False, "Livre introuvable.")

        # Réservations actives ?
        if any(r.get("book_id") == book_id and r.get("status") in ("en_attente", "prete") for r in reservations):
            return ServiceResult(False, "Suppression impossible : réservations actives sur ce livre.")

        # Exemplaires liés
        related_copies = [c for c in copies if c.get("book_id") == book_id]
        related_copy_ids = {c.get("copy_id") for c in related_copies}

        # Emprunts actifs sur ces exemplaires ?
        if any(l.get("copy_id") in related_copy_ids and l.get("returned_at") in (None, "", "null") for l in loans):
            return ServiceResult(False, "Suppression impossible : emprunt actif sur un exemplaire de ce livre.")

        # Suppression : livre + exemplaires
        books = [b for b in books if b.get("book_id") != book_id]
        copies = [c for c in copies if c.get("book_id") != book_id]

        db["books"] = books
        db["copies"] = copies
        save_db(db)

        return ServiceResult(True, "Livre supprimé (et ses exemplaires).")

    def add_copy(self, copy_id: str, book_id: str, status: str = "disponible") -> ServiceResult:
        copy_id = copy_id.strip()
        book_id = book_id.strip()
        status = (status or "disponible").strip()

        if not copy_id:
            return ServiceResult(False, "ID exemplaire obligatoire (ex: C020).")
        if not book_id:
            return ServiceResult(False, "ID livre obligatoire.")

        if status not in self.VALID_COPY_STATUS:
            return ServiceResult(False, f"Statut invalide. Valeurs: {', '.join(self.VALID_COPY_STATUS)}")

        db = load_db()
        books = db.get("books", [])
        copies = db.get("copies", [])

        if not any(b.get("book_id") == book_id for b in books):
            return ServiceResult(False, "Livre introuvable (ID livre invalide).")

        if any(c.get("copy_id") == copy_id for c in copies):
            return ServiceResult(False, "Un exemplaire avec cet ID existe déjà.")

        copies.append({"copy_id": copy_id, "book_id": book_id, "status": status})
        db["copies"] = copies
        save_db(db)
        return ServiceResult(True, "Exemplaire ajouté.")

    def delete_copy(self, copy_id: str) -> ServiceResult:

    #Supprime un exemplaire uniquement si: pas d'emprunt actif sur l exemplaire pas 'reserve' -> (réservation prête)

        copy_id = copy_id.strip()
        if not copy_id:
            return ServiceResult(False, "ID exemplaire obligatoire.")

        db = load_db()
        copies = db.get("copies", [])
        loans = db.get("loans", [])

        copy = next((c for c in copies if c.get("copy_id") == copy_id), None)
        if not copy:
            return ServiceResult(False, "Exemplaire introuvable.")

        if copy.get("status") == "reserve":
            return ServiceResult(False, "Suppression impossible : exemplaire réservé (réservation prête).")

        if any(l.get("copy_id") == copy_id and l.get("returned_at") in (None, "", "null") for l in loans):
            return ServiceResult(False, "Suppression impossible : emprunt actif sur cet exemplaire.")

        copies = [c for c in copies if c.get("copy_id") != copy_id]
        db["copies"] = copies
        save_db(db)
        return ServiceResult(True, "Exemplaire supprimé.")

    def set_copy_status(self, copy_id: str, status: str) -> ServiceResult:
        copy_id = copy_id.strip()
        status = status.strip()

        if not copy_id:
            return ServiceResult(False, "ID exemplaire obligatoire.")
        if status not in self.VALID_COPY_STATUS:
            return ServiceResult(False, f"Statut invalide. Valeurs: {', '.join(self.VALID_COPY_STATUS)}")

        db = load_db()
        copies = db.get("copies", [])

        for c in copies:
            if c.get("copy_id") == copy_id:
                # garde-fou : ne pas forcer dispo si reserve
                if c.get("status") == "reserve" and status == "disponible":
                    return ServiceResult(False, "Impossible : exemplaire lié à une réservation prête.")
                c["status"] = status
                db["copies"] = copies
                save_db(db)
                return ServiceResult(True, "Statut exemplaire mis à jour.")

        return ServiceResult(False, "Exemplaire introuvable.")
