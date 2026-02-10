
from tkinter import ttk

from ..services.auth_service import AuthService


class LoginView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.auth = AuthService()

        self.auth.ensure_admin_seed()

        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Connexion", style="Title.TLabel")
        title.grid(row=0, column=0, sticky="w", pady=(0, 16))

        card = ttk.Frame(self, style="Card.TFrame", padding=18)
        card.grid(row=1, column=0, sticky="nsew")
        card.columnconfigure(1, weight=1)

        ttk.Label(card, text="Nom d'utilisateur").grid(row=0, column=0, sticky="w", pady=8)
        self.username = ttk.Entry(card, width=28)
        self.username.grid(row=0, column=1, sticky="ew", padx=(12, 0), pady=8)

        ttk.Label(card, text="Mot de passe").grid(row=1, column=0, sticky="w", pady=8)
        self.password = ttk.Entry(card, show="•", width=28)
        self.password.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=8)

        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, sticky="w", pady=(16, 0))

        ttk.Button(btns, text="Se connecter", command=self.on_login).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(btns, text="Créer un compte", command=self.go_register).grid(row=0, column=1)

        self.msg = ttk.Label(self, text="", style="Muted.TLabel")
        self.msg.grid(row=3, column=0, sticky="w", pady=(12, 0))

        self.username.focus_set()
        self.password.bind("<Return>", lambda _e: self.on_login())

    def go_register(self):
        self.msg.config(text="")
        self.app.show_page("Register")

    def on_login(self):
        u = self.username.get().strip()
        p = self.password.get()

        res = self.auth.login(u, p)
        self.msg.config(text=res.message)

        if res.ok and res.user:
            self.app.set_current_user(res.user)
            self.app.show_page("UserHome")
