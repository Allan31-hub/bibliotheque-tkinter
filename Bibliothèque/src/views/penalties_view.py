
from tkinter import ttk

from ..services.penalty_service import PenaltyService
from ..services.export_service import ExportService


class PenaltiesView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.penalties = PenaltyService()
        self.exporter = ExportService()

        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        title = ttk.Label(self, text="Pénalités", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 12))

        filt = ttk.Frame(self)
        filt.grid(row=1, column=0, sticky="w", pady=(0, 10))

        ttk.Label(filt, text="Afficher").grid(row=0, column=0, padx=(0, 8))
        self.filter_var = ttk.Combobox(filt, state="readonly", values=["Toutes", "Non payées", "Payées"], width=16)
        self.filter_var.current(0)
        self.filter_var.grid(row=0, column=1, padx=(0, 10))
        ttk.Button(filt, text="Appliquer", command=self.refresh).grid(row=0, column=2, padx=(0, 10))

        ttk.Button(filt, text="Payer tout", command=self.pay_all).grid(row=0, column=3)
        ttk.Button(filt, text="Exporter CSV (Mes pénalités)", command=self.export_penalties).grid(row=0, column=4, padx=(10, 0))
        ttk.Button(filt, text="Retour accueil", command=lambda: app.show_page("UserHome")).grid(row=0, column=5, padx=(10, 0))

        card = ttk.Frame(self, style="Card.TFrame", padding=12)
        card.grid(row=2, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)
        card.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(card, columns=("date", "motif", "montant", "statut"), show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        self.tree.heading("date", text="Date")
        self.tree.heading("motif", text="Motif")
        self.tree.heading("montant", text="Montant (€)")
        self.tree.heading("statut", text="Statut")

        self.tree.column("date", width=110, anchor="center")
        self.tree.column("motif", width=560, anchor="w")
        self.tree.column("montant", width=120, anchor="center")
        self.tree.column("statut", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(card, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.msg = ttk.Label(self, text="", style="Muted.TLabel", wraplength=900)
        self.msg.grid(row=3, column=0, sticky="w", pady=(10, 0))

        self.refresh()

    def refresh(self):
        self.msg.config(text="")

        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        all_penalties = self.penalties.list_penalties(self.app.current_user)

        mode = self.filter_var.get()
        if mode == "Non payées":
            all_penalties = [p for p in all_penalties if not p.is_paid]
        elif mode == "Payées":
            all_penalties = [p for p in all_penalties if p.is_paid]

        all_penalties.sort(key=lambda p: p.created_at, reverse=True)

        total_unpaid = 0.0
        for p in all_penalties:
            statut = "PAYÉE" if p.is_paid else "À PAYER"
            if not p.is_paid:
                total_unpaid += float(p.amount)

            self.tree.insert(
                "",
                "end",
                iid=p.penalty_id,
                values=(
                    (p.created_at or "")[:10],
                    p.reason,
                    f"{float(p.amount):.2f}",
                    statut,
                ),
            )

        if mode == "Toutes":
            self.msg.config(text=f"Total non payé : {total_unpaid:.2f}€")
        elif mode == "Non payées":
            self.msg.config(text=f"Total à payer : {total_unpaid:.2f}€")
        else:
            self.msg.config(text=f"{len(all_penalties)} pénalité(s) affichée(s).")

    def pay_all(self):
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return

        res = self.penalties.pay_all(self.app.current_user)
        self.msg.config(text=res.message)
        self.refresh()

    def export_penalties(self):
        if not self.app.current_user:
            self.msg.config(text="Tu dois être connecté.")
            return
        res = self.exporter.export_penalties_for_user(self.app.current_user.username)
        self.msg.config(text=f"{res.message} Fichier : {res.path}" if res.ok else res.message)
