
from tkinter import ttk

from ..services.reservation_service import ReservationService


class UserHomeView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.reservations = ReservationService()

        self.columnconfigure(0, weight=1)

        self.title = ttk.Label(self, text="Accueil", style="Title.TLabel")
        self.title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.subtitle = ttk.Label(self, text="", style="Muted.TLabel", wraplength=900)
        self.subtitle.grid(row=1, column=0, sticky="w", pady=(0, 18))

        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.grid(row=2, column=0, sticky="ew")
        card.columnconfigure(0, weight=1)

        self.badge = ttk.Label(card, text="", style="Muted.TLabel")
        self.badge.grid(row=0, column=0, sticky="w", pady=(0, 10))

        #zone boutons
        actions = ttk.Frame(card)
        actions.grid(row=1, column=0, sticky="w")

        ttk.Button(actions, text="Catalogue", command=lambda: self.app.show_page("Catalog")).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(actions, text="Mes emprunts", command=lambda: self.app.show_page("MyLoans")).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(actions, text="Pénalités", command=lambda: self.app.show_page("Penalties")).grid(row=0, column=2, padx=(0, 10))

        #bouton Administration visible seulement si admin
        self.admin_btn = ttk.Button(actions, text="Administration", command=lambda: self.app.show_page("Admin"))
        self.logout_btn = ttk.Button(actions, text="Déconnexion", command=self.logout)

        #placement initial (mis à jour dans set_user)
        self.admin_btn.grid_remove()
        self.logout_btn.grid(row=0, column=3)

        self.set_user("")

    def set_user(self, username: str):
        if username:
            self.title.config(text=f"Bienvenue, {username}")
            self.subtitle.config(text="Choisis une action. Tes réservations et emprunts sont gérés automatiquement.")
        else:
            self.title.config(text="Accueil")
            self.subtitle.config(text="")


        if self.app.current_user and getattr(self.app.current_user, "is_admin", False):
            self.admin_btn.grid(row=0, column=3, padx=(0, 10))
            self.logout_btn.grid(row=0, column=4)
        else:
            self.admin_btn.grid_remove()
            self.logout_btn.grid(row=0, column=3)

        self.refresh_badge()

    def refresh_badge(self):
        if not self.app.current_user:
            self.badge.config(text="")
            return

        ready = self.reservations.get_ready_for_user(self.app.current_user)
        if ready:
            self.badge.config(text="1 réservation est prête. Va dans « Mes emprunts » pour l’emprunter.")
        else:
            self.badge.config(text="")

    def logout(self):
        self.app.set_current_user(None)
        self.app.show_page("Login")
