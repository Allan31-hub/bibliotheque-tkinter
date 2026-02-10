
from tkinter import ttk

from ..storage import load_db
from ..services.admin_service import AdminService


class AdminView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.admin = AdminService()

        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Administration", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        self.msg = ttk.Label(self, text="", style="Muted.TLabel", wraplength=900)
        self.msg.grid(row=1, column=0, sticky="w", pady=(0, 10))

        tabs = ttk.Notebook(self)
        tabs.grid(row=2, column=0, sticky="ew")

        #onglet ajouter livre
        book_tab = ttk.Frame(tabs, padding=12)
        tabs.add(book_tab, text="Ajouter un livre")
        book_tab.columnconfigure(1, weight=1)

        ttk.Label(book_tab, text="ID livre (Bxxx)").grid(row=0, column=0, sticky="w", pady=6)
        self.book_id = ttk.Entry(book_tab)
        self.book_id.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(book_tab, text="Titre").grid(row=1, column=0, sticky="w", pady=6)
        self.book_title = ttk.Entry(book_tab)
        self.book_title.grid(row=1, column=1, sticky="ew", pady=6)

        ttk.Label(book_tab, text="Auteur").grid(row=2, column=0, sticky="w", pady=6)
        self.book_author = ttk.Entry(book_tab)
        self.book_author.grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(book_tab, text="Catégorie").grid(row=3, column=0, sticky="w", pady=6)
        self.book_category = ttk.Entry(book_tab)
        self.book_category.grid(row=3, column=1, sticky="ew", pady=6)

        ttk.Button(book_tab, text="Ajouter le livre", command=self.add_book).grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        #onglet ajouter exemplaire
        copy_tab = ttk.Frame(tabs, padding=12)
        tabs.add(copy_tab, text="Ajouter un exemplaire")
        copy_tab.columnconfigure(1, weight=1)

        ttk.Label(copy_tab, text="ID exemplaire (Cxxx)").grid(row=0, column=0, sticky="w", pady=6)
        self.copy_id = ttk.Entry(copy_tab)
        self.copy_id.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(copy_tab, text="ID livre").grid(row=1, column=0, sticky="w", pady=6)
        self.copy_book_id = ttk.Entry(copy_tab)
        self.copy_book_id.grid(row=1, column=1, sticky="ew", pady=6)

        ttk.Label(copy_tab, text="Statut").grid(row=2, column=0, sticky="w", pady=6)
        self.copy_status = ttk.Combobox(copy_tab, state="readonly", values=list(self.admin.VALID_COPY_STATUS), width=24)
        self.copy_status.set("disponible")
        self.copy_status.grid(row=2, column=1, sticky="w", pady=6)

        ttk.Button(copy_tab, text="Ajouter l'exemplaire", command=self.add_copy).grid(row=3, column=0, columnspan=2, sticky="w", pady=(10, 0))

        #onglet gerer exemplaires
        manage_tab = ttk.Frame(tabs, padding=12)
        tabs.add(manage_tab, text="Gérer les exemplaires")
        manage_tab.columnconfigure(0, weight=1)
        manage_tab.rowconfigure(1, weight=1)

        top = ttk.Frame(manage_tab)
        top.grid(row=0, column=0, sticky="ew")
        top.columnconfigure(1, weight=1)

        ttk.Label(top, text="Filtre (ID livre ou ID exemplaire)").grid(row=0, column=0, sticky="w", pady=6)
        self.filter_entry = ttk.Entry(top)
        self.filter_entry.grid(row=0, column=1, sticky="ew", padx=(10, 10), pady=6)
        ttk.Button(top, text="Rafraîchir", command=self.reload_copies).grid(row=0, column=2, pady=6)

        self.copies_tree = ttk.Treeview(manage_tab, columns=("copy", "book", "status"), show="headings", height=10)
        self.copies_tree.grid(row=1, column=0, sticky="nsew", pady=(10, 10))
        self.copies_tree.heading("copy", text="Exemplaire")
        self.copies_tree.heading("book", text="Livre")
        self.copies_tree.heading("status", text="Statut")
        self.copies_tree.column("copy", width=140, anchor="w")
        self.copies_tree.column("book", width=140, anchor="w")
        self.copies_tree.column("status", width=140, anchor="center")

        bottom = ttk.Frame(manage_tab)
        bottom.grid(row=2, column=0, sticky="w")

        ttk.Label(bottom, text="Nouveau statut").grid(row=0, column=0, padx=(0, 8))
        self.new_status = ttk.Combobox(bottom, state="readonly", values=list(self.admin.VALID_COPY_STATUS), width=18)
        self.new_status.set("disponible")
        self.new_status.grid(row=0, column=1, padx=(0, 10))

        ttk.Button(bottom, text="Appliquer au sélectionné", command=self.apply_status).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(bottom, text="Supprimer exemplaire sélectionné", command=self.delete_selected_copy).grid(row=0, column=3)

        #onglet ssupprimer (livres)
        del_tab = ttk.Frame(tabs, padding=12)
        tabs.add(del_tab, text="Supprimer")
        del_tab.columnconfigure(1, weight=1)

        ttk.Label(del_tab, text="Supprimer un livre par ID").grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Label(del_tab, text="ID livre").grid(row=1, column=0, sticky="w", pady=6)
        self.del_book_id = ttk.Entry(del_tab)
        self.del_book_id.grid(row=1, column=1, sticky="ew", pady=6)
        ttk.Button(del_tab, text="Supprimer le livre", command=self.delete_book).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

        nav = ttk.Frame(self)
        nav.grid(row=3, column=0, sticky="w", pady=(14, 0))
        ttk.Button(nav, text="Retour accueil", command=lambda: app.show_page("UserHome")).grid(row=0, column=0)

        self.reload_copies()

    def _require_admin(self) -> bool:
        if not self.app.current_user or not getattr(self.app.current_user, "is_admin", False):
            self.msg.config(text="Accès refusé : administrateur uniquement.")
            return False
        return True

    def add_book(self):
        if not self._require_admin():
            return
        res = self.admin.add_book(
            self.book_id.get(),
            self.book_title.get(),
            self.book_author.get(),
            self.book_category.get(),
        )
        self.msg.config(text=res.message)
        if res.ok:
            self.book_id.delete(0, "end")
            self.book_title.delete(0, "end")
            self.book_author.delete(0, "end")
            self.book_category.delete(0, "end")

    def add_copy(self):
        if not self._require_admin():
            return
        res = self.admin.add_copy(
            self.copy_id.get(),
            self.copy_book_id.get(),
            self.copy_status.get(),
        )
        self.msg.config(text=res.message)
        if res.ok:
            self.copy_id.delete(0, "end")
            self.copy_book_id.delete(0, "end")
            self.copy_status.set("disponible")
            self.reload_copies()

    def reload_copies(self):
        if not self._require_admin():
            return

        db = load_db()
        copies = db.get("copies", [])
        f = self.filter_entry.get().strip().lower()

        rows = []
        for c in copies:
            cid = str(c.get("copy_id", ""))
            bid = str(c.get("book_id", ""))
            st = str(c.get("status", ""))
            if f and (f not in cid.lower()) and (f not in bid.lower()):
                continue
            rows.append((cid, bid, st))

        for item in self.copies_tree.get_children():
            self.copies_tree.delete(item)
        for cid, bid, st in rows:
            self.copies_tree.insert("", "end", iid=cid, values=(cid, bid, st))

        self.msg.config(text=f"{len(rows)} exemplaire(s) affiché(s).")

    def apply_status(self):
        if not self._require_admin():
            return
        sel = self.copies_tree.selection()
        if not sel:
            self.msg.config(text="Sélectionne un exemplaire.")
            return

        copy_id = sel[0]
        status = self.new_status.get()
        res = self.admin.set_copy_status(copy_id, status)
        self.msg.config(text=res.message)
        self.reload_copies()

    def delete_selected_copy(self):
        if not self._require_admin():
            return
        sel = self.copies_tree.selection()
        if not sel:
            self.msg.config(text="Sélectionne un exemplaire.")
            return
        copy_id = sel[0]
        res = self.admin.delete_copy(copy_id)
        self.msg.config(text=res.message)
        self.reload_copies()

    def delete_book(self):
        if not self._require_admin():
            return
        res = self.admin.delete_book(self.del_book_id.get())
        self.msg.config(text=res.message)
        if res.ok:
            self.del_book_id.delete(0, "end")
            self.reload_copies()
