
from tkinter import ttk

from ..storage import load_db
from ..models import Book, Copy
from ..services.library_service import LibraryService
from ..services.reservation_service import ReservationService
from ..services.export_service import ExportService


class CatalogView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.library = LibraryService()
        self.reservations = ReservationService()
        self.exporter = ExportService()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        title = ttk.Label(self, text="Catalogue", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        filters = ttk.Frame(self)
        filters.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        filters.columnconfigure(1, weight=1)

        ttk.Label(filters, text="Recherche").grid(row=0, column=0, sticky="w")
        self.search_entry = ttk.Entry(filters)
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=(10, 12))

        ttk.Label(filters, text="Catégorie").grid(row=0, column=2, sticky="w")
        self.category_var = ttk.Combobox(filters, state="readonly", width=22, values=["Toutes"])
        self.category_var.current(0)
        self.category_var.grid(row=0, column=3, sticky="w", padx=(10, 0))

        ttk.Button(filters, text="Rechercher", command=self.apply_filters).grid(row=0, column=4, padx=(12, 0))
        ttk.Button(filters, text="Réinitialiser", command=self.reset_filters).grid(row=0, column=5, padx=(8, 0))

        card = ttk.Frame(self, style="Card.TFrame", padding=12)
        card.grid(row=2, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(0, weight=1)

        columns = ("titre", "auteur", "categorie", "disponibles", "total")
        self.tree = ttk.Treeview(card, columns=columns, show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        for key, txt in [
            ("titre", "Titre"),
            ("auteur", "Auteur"),
            ("categorie", "Catégorie"),
            ("disponibles", "Dispo"),
            ("total", "Total"),
        ]:
            self.tree.heading(key, text=txt)

        self.tree.column("titre", width=340, anchor="w")
        self.tree.column("auteur", width=220, anchor="w")
        self.tree.column("categorie", width=140, anchor="w")
        self.tree.column("disponibles", width=70, anchor="center")
        self.tree.column("total", width=70, anchor="center")

        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        actions = ttk.Frame(self)
        actions.grid(row=3, column=0, sticky="w", pady=(12, 0))

        self.btn_borrow = ttk.Button(actions, text="Emprunter", command=self.borrow_selected)
        self.btn_borrow.grid(row=0, column=0, padx=(0, 10))

        self.btn_reserve = ttk.Button(actions, text="Réserver (FIFO)", command=self.reserve_selected)
        self.btn_reserve.grid(row=0, column=1, padx=(0, 10))

        ttk.Button(actions, text="Exporter CSV (Catalogue)", command=self.export_catalog).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(actions, text="Retour accueil", command=lambda: app.show_page("UserHome")).grid(row=0, column=3)

        self.msg = ttk.Label(self, text="", style="Muted.TLabel", wraplength=900)
        self.msg.grid(row=4, column=0, sticky="w", pady=(10, 0))

        self._rows = []
        self.reload_from_db()

        self.search_entry.bind("<Return>", lambda _e: self.apply_filters())
        self.tree.bind("<<TreeviewSelect>>", lambda _e: self.on_select())

    def reload_from_db(self):
        db = load_db()
        books = [Book.from_dict(b) for b in db.get("books", [])]
        copies = [Copy.from_dict(c) for c in db.get("copies", [])]

        copies_by_book = {}
        for c in copies:
            copies_by_book.setdefault(c.book_id, []).append(c)

        rows = []
        for b in books:
            all_copies = copies_by_book.get(b.book_id, [])
            total = len(all_copies)
            dispo = sum(1 for c in all_copies if c.status == "disponible")
            rows.append({"id": b.book_id, "titre": b.title, "auteur": b.author, "categorie": b.category, "dispo": dispo, "total": total})

        self._rows = rows
        self._populate_categories()
        self.refresh_table(self._rows)

    def _populate_categories(self):
        cats = sorted({r["categorie"] for r in self._rows}) if self._rows else []
        self.category_var["values"] = ["Toutes"] + cats
        self.category_var.current(0)

    def refresh_table(self, rows):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in rows:
            self.tree.insert("", "end", iid=r["id"], values=(r["titre"], r["auteur"], r["categorie"], r["dispo"], r["total"]))
        self.msg.config(text=f"{len(rows)} livre(s) affiché(s).")
        self.on_select()

    def apply_filters(self):
        q = self.search_entry.get().strip().lower()
        cat = self.category_var.get()

        def match(r):
            if cat != "Toutes" and r["categorie"] != cat:
                return False
            if not q:
                return True
            hay = f'{r["titre"]} {r["auteur"]} {r["categorie"]}'.lower()
            return q in hay

        self.refresh_table([r for r in self._rows if match(r)])

    def reset_filters(self):
        self.search_entry.delete(0, "end")
        self.category_var.current(0)
        self.refresh_table(self._rows)

    def _get_selected_book_id(self):
        selected = self.tree.selection()
        if not selected:
            return None
        return selected[0]

    def on_select(self):
        book_id = self._get_selected_book_id()
        if not book_id:
            self.btn_borrow.config(state="disabled")
            self.btn_reserve.config(state="disabled")
            return

        self.btn_borrow.config(state="normal")
        self.btn_reserve.config(state="normal")

        if not self.app.current_user:
            self.msg.config(text="Connecte-toi pour emprunter / réserver.")
            return

        active = self.reservations.get_active_for_user_book(self.app.current_user, book_id)
        if active:
            self.btn_reserve.config(state="disabled")
            if active.status == "prete":
                self.msg.config(text="Tu as déjà une réservation prête pour ce livre. Va dans « Mes emprunts » pour l’emprunter.")
            else:
                pos = self.reservations.queue_position(self.app.current_user, book_id)
                self.msg.config(text=f"Réservation en attente. Position dans la file : {pos}." if pos else "Réservation en attente.")
            return

        row = next((r for r in self._rows if r["id"] == book_id), None)
        if row and row["dispo"] == 0:
            self.msg.config(text="Aucun exemplaire disponible : tu peux réserver (FIFO).")
        else:
            self.msg.config(text="")

    def borrow_selected(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté pour emprunter.")
            return

        book_id = self._get_selected_book_id()
        if not book_id:
            self.msg.config(text="Sélectionne un livre dans la liste.")
            return

        res = self.library.borrow_book(self.app.current_user, book_id)
        self.msg.config(text=res.message)
        if res.ok:
            self.reload_from_db()

    def reserve_selected(self):
        self.msg.config(text="")
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté pour réserver.")
            return

        book_id = self._get_selected_book_id()
        if not book_id:
            self.msg.config(text="Sélectionne un livre dans la liste.")
            return

        res = self.reservations.create(self.app.current_user, book_id)
        self.msg.config(text=res.message)
        self.on_select()

    def export_catalog(self):
        res = self.exporter.export_catalog()
        if res.ok:
            self.msg.config(text=f"{res.message} Fichier : {res.path}")
        else:
            self.msg.config(text=res.message)
