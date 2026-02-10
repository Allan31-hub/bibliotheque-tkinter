
from tkinter import ttk

from ..services.loan_service import LoanService
from ..services.library_service import LibraryService
from ..services.reservation_service import ReservationService
from ..services.export_service import ExportService
from ..storage import load_db
from ..models import Book, Copy


class MyLoansView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.loans = LoanService()
        self.library = LibraryService()
        self.reservations = ReservationService()
        self.exporter = ExportService()

        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Mes emprunts", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.grid(row=1, column=0, sticky="ew")
        card.columnconfigure(0, weight=1)

        self.info = ttk.Label(card, text="", style="Muted.TLabel", wraplength=900)
        self.info.grid(row=0, column=0, sticky="w")

        res_card = ttk.Frame(self, style="Card.TFrame", padding=12)
        res_card.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        res_card.columnconfigure(0, weight=1)

        ttk.Label(res_card, text="Mes réservations", style="Muted.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.res_list = ttk.Treeview(res_card, columns=("livre", "statut", "date"), show="headings", height=5)
        self.res_list.grid(row=1, column=0, sticky="ew")
        self.res_list.heading("livre", text="Livre")
        self.res_list.heading("statut", text="Statut")
        self.res_list.heading("date", text="Créée le")
        self.res_list.column("livre", width=420, anchor="w")
        self.res_list.column("statut", width=120, anchor="center")
        self.res_list.column("date", width=120, anchor="center")

        hist_card = ttk.Frame(self, style="Card.TFrame", padding=12)
        hist_card.grid(row=3, column=0, sticky="nsew", pady=(12, 0))
        hist_card.columnconfigure(0, weight=1)

        ttk.Label(hist_card, text="Historique des emprunts (rendus)", style="Muted.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.hist_list = ttk.Treeview(
            hist_card,
            columns=("livre", "exemplaire", "emprunt", "retour"),
            show="headings",
            height=6,
        )
        self.hist_list.grid(row=1, column=0, sticky="ew")
        self.hist_list.heading("livre", text="Livre")
        self.hist_list.heading("exemplaire", text="Exemplaire")
        self.hist_list.heading("emprunt", text="Emprunté le")
        self.hist_list.heading("retour", text="Rendu le")

        self.hist_list.column("livre", width=420, anchor="w")
        self.hist_list.column("exemplaire", width=120, anchor="center")
        self.hist_list.column("emprunt", width=120, anchor="center")
        self.hist_list.column("retour", width=120, anchor="center")

        actions = ttk.Frame(self)
        actions.grid(row=4, column=0, sticky="w", pady=(14, 0))

        ttk.Button(actions, text="Rafraîchir", command=self.refresh).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(actions, text="Retourner le livre", command=self.return_book).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(actions, text="Emprunter ma réservation prête", command=self.borrow_ready).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(actions, text="Annuler la réservation sélectionnée", command=self.cancel_selected_reservation).grid(row=0, column=3, padx=(0, 10))
        ttk.Button(actions, text="Exporter CSV (Mes réservations)", command=self.export_reservations).grid(row=0, column=4, padx=(0, 10))

        ttk.Button(actions, text="Déclarer perdu", command=self.declare_lost).grid(row=1, column=1, padx=(0, 10), pady=(10, 0))
        ttk.Button(actions, text="Déclarer endommagé", command=self.declare_damaged).grid(row=1, column=2, padx=(0, 10), pady=(10, 0))
        ttk.Button(actions, text="Retour accueil", command=lambda: app.show_page("UserHome")).grid(row=1, column=4, pady=(10, 0))

        self.msg = ttk.Label(self, text="", style="Muted.TLabel", wraplength=900)
        self.msg.grid(row=5, column=0, sticky="w", pady=(10, 0))

        self.refresh()

    def _book_label(self, book_id: str) -> str:
        db = load_db()
        books = [Book.from_dict(b) for b in db.get("books", [])]
        b = next((x for x in books if x.book_id == book_id), None)
        return f"{b.title} — {b.author}" if b else book_id

    def _copy_to_book_label(self, copy_id: str) -> str:
        db = load_db()
        copies = [Copy.from_dict(c) for c in db.get("copies", [])]
        books = [Book.from_dict(b) for b in db.get("books", [])]

        cp = next((c for c in copies if c.copy_id == copy_id), None)
        if not cp:
            return copy_id
        bk = next((b for b in books if b.book_id == cp.book_id), None)
        return f"{bk.title} — {bk.author}" if bk else cp.book_id

    def refresh(self):
        self.msg.config(text="")

        if not self.app.current_user:
            self.info.config(text="Tu dois être connecté.")
            return

        db = load_db()

        loan = self.loans.get_active_loan_for_user(self.app.current_user)
        if not loan:
            self.info.config(text="Aucun emprunt en cours.")
        else:
            copies = [Copy.from_dict(c) for c in db.get("copies", [])]
            books = [Book.from_dict(b) for b in db.get("books", [])]

            copy = next((c for c in copies if c.copy_id == loan.copy_id), None)
            book = next((b for b in books if copy and b.book_id == copy.book_id), None)

            if book:
                txt = (
                    f"Emprunt en cours :\n"
                    f" Titre : {book.title}\n"
                    f" Auteur : {book.author}\n"
                    f" Catégorie : {book.category}\n"
                    f" Emprunté le : {loan.borrowed_at[:10]}\n"
                    f" Retour prévu : {loan.due_at[:10]}\n"
                    f" Exemplaire : {loan.copy_id}"
                )
            else:
                txt = (
                    f"Emprunt en cours :\n"
                    f" Exemplaire : {loan.copy_id}\n"
                    f" Emprunté le : {loan.borrowed_at[:10]}\n"
                    f" Retour prévu : {loan.due_at[:10]}"
                )
            self.info.config(text=txt)

        for item in self.res_list.get_children():
            self.res_list.delete(item)

        res_list = self.reservations.list_for_user(self.app.current_user)
        res_list.sort(key=lambda r: r.created_at, reverse=True)

        for r in res_list:
            if r.status in ("consommee", "annulee"):
                continue
            label = self._book_label(r.book_id)
            statut = "PRETE" if r.status == "prete" else "EN ATTENTE"
            self.res_list.insert("", "end", iid=r.reservation_id, values=(label, statut, r.created_at[:10]))

        ready = self.reservations.get_ready_for_user(self.app.current_user)
        if ready:
            self.msg.config(text=f"Réservation PRETE : {self._book_label(ready.book_id)}. Clique sur « Emprunter ma réservation prête ».")

        for item in self.hist_list.get_children():
            self.hist_list.delete(item)

        all_loans = db.get("loans", [])
        user_loans = [l for l in all_loans if l.get("username") == self.app.current_user.username and l.get("returned_at") not in (None, "", "null")]
        user_loans.sort(key=lambda l: l.get("returned_at", ""), reverse=True)

        for l in user_loans[:50]:
            copy_id = l.get("copy_id", "")
            book_label = self._copy_to_book_label(copy_id)
            borrowed = (l.get("borrowed_at") or "")[:10]
            returned = (l.get("returned_at") or "")[:10]
            self.hist_list.insert("", "end", values=(book_label, copy_id, borrowed, returned))

    def return_book(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.loans.return_loan(self.app.current_user)
        self.msg.config(text=res.message)
        self.refresh()

    def borrow_ready(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.library.borrow_ready_reservation(self.app.current_user)
        self.msg.config(text=res.message)
        self.refresh()

    def cancel_selected_reservation(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        selected = self.res_list.selection()
        if not selected:
            self.msg.config(text="Sélectionne une réservation dans la liste.")
            return
        reservation_id = selected[0]
        res = self.reservations.cancel(self.app.current_user, reservation_id)
        self.msg.config(text=res.message)
        self.refresh()

    def export_reservations(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.exporter.export_reservations_for_user(self.app.current_user.username)
        self.msg.config(text=f"{res.message} Fichier : {res.path}" if res.ok else res.message)

    def declare_lost(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.loans.declare_lost(self.app.current_user)
        self.msg.config(text=res.message)
        self.refresh()

    def declare_damaged(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.loans.declare_damaged(self.app.current_user)
        self.msg.config(text=res.message)
        self.refresh()
