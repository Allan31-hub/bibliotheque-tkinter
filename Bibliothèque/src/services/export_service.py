
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from ..storage import load_db
from ..models import Book, Copy


@dataclass
class ExportResult:
    ok: bool
    message: str
    path: Optional[str] = None


def ts_slug() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def ensure_exports_dir() -> Path:
    p = Path("exports")
    p.mkdir(parents=True, exist_ok=True)
    return p


class ExportService:
    def export_catalog(self) -> ExportResult:
        db = load_db()
        books = [Book.from_dict(b) for b in db.get("books", [])]
        copies = [Copy.from_dict(c) for c in db.get("copies", [])]

        copies_by_book: Dict[str, List[Copy]] = {}
        for c in copies:
            copies_by_book.setdefault(c.book_id, []).append(c)

        out_dir = ensure_exports_dir()
        out_path = out_dir / f"catalogue_{ts_slug()}.csv"

        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["book_id", "titre", "auteur", "categorie", "disponibles", "total"])
            for b in books:
                all_copies = copies_by_book.get(b.book_id, [])
                total = len(all_copies)
                dispo = sum(1 for c in all_copies if c.status == "disponible")
                w.writerow([b.book_id, b.title, b.author, b.category, dispo, total])

        return ExportResult(True, "Export catalogue créé.", str(out_path))

    def export_penalties_for_user(self, username: str) -> ExportResult:
        db = load_db()
        penalties = [p for p in db.get("penalties", []) if p.get("username") == username]

        out_dir = ensure_exports_dir()
        out_path = out_dir / f"penalites_{username}_{ts_slug()}.csv"

        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["penalty_id", "username", "montant", "motif", "created_at", "is_paid", "paid_at"])
            for p in sorted(penalties, key=lambda x: x.get("created_at", ""), reverse=True):
                w.writerow([
                    p.get("penalty_id", ""),
                    p.get("username", ""),
                    p.get("amount", ""),
                    p.get("reason", ""),
                    p.get("created_at", ""),
                    p.get("is_paid", False),
                    p.get("paid_at", ""),
                ])

        return ExportResult(True, "Export pénalités créé.", str(out_path))

    def export_reservations_for_user(self, username: str) -> ExportResult:
        db = load_db()
        reservations = [r for r in db.get("reservations", []) if r.get("username") == username]

        out_dir = ensure_exports_dir()
        out_path = out_dir / f"reservations_{username}_{ts_slug()}.csv"

        with out_path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["reservation_id", "username", "book_id", "created_at", "status", "ready_copy_id"])
            for r in sorted(reservations, key=lambda x: x.get("created_at", ""), reverse=True):
                w.writerow([
                    r.get("reservation_id", ""),
                    r.get("username", ""),
                    r.get("book_id", ""),
                    r.get("created_at", ""),
                    r.get("status", ""),
                    r.get("ready_copy_id", ""),
                ])

        return ExportResult(True, "Export réservations créé.", str(out_path))
