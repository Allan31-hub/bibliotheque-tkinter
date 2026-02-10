
from tkinter import ttk


class UserHomeView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app

        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Accueil", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 16))

        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.grid(row=1, column=0, sticky="nsew")
        card.columnconfigure(0, weight=1)

        self.welcome = ttk.Label(card, text="Bienvenue !", font=("Segoe UI", 14, "bold"))
        self.welcome.grid(row=0, column=0, sticky="w", pady=(0, 8))

        ttk.Label(
            card,
            text="Accès rapide : catalogue, mes emprunts, pénalités. (Réservations ensuite.)",
            style="Muted.TLabel",
            wraplength=820
        ).grid(row=1, column=0, sticky="w")

        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, sticky="w", pady=(16, 0))

        ttk.Button(btns, text="Catalogue", command=lambda: app.show_page("Catalog")).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(btns, text="Mes emprunts", command=lambda: app.show_page("MyLoans")).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(btns, text="Pénalités", command=lambda: app.show_page("Penalties")).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(btns, text="Déconnexion", command=self.on_logout).grid(row=0, column=3)

    def set_user(self, username: str):
        if username:
            self.welcome.config(text=f"Bienvenue, {username} !")
        else:
            self.welcome.config(text="Bienvenue !")

    def on_logout(self):
        self.app.set_current_user(None)
        self.app.show_page("Login")
