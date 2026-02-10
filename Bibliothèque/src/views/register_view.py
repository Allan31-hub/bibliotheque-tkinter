
from tkinter import ttk

from ..services.auth_service import AuthService


class RegisterView(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=24)
        self.app = app
        self.auth = AuthService()

        self.columnconfigure(0, weight=1)

        title = ttk.Label(self, text="Inscription", style="Title.TLabel")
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

        ttk.Label(card, text="Confirmer").grid(row=2, column=0, sticky="w", pady=8)
        self.confirm = ttk.Entry(card, show="•", width=28)
        self.confirm.grid(row=2, column=1, sticky="ew", padx=(12, 0), pady=8)

        ttk.Label(card, text="Abonnement").grid(row=3, column=0, sticky="w", pady=8)
        self.subscription = ttk.Combobox(card, state="readonly", values=["basique", "premium", "VIP"], width=25)
        self.subscription.current(0)
        self.subscription.grid(row=3, column=1, sticky="w", padx=(12, 0), pady=8)

        btns = ttk.Frame(self)
        btns.grid(row=2, column=0, sticky="w", pady=(16, 0))

        ttk.Button(btns, text="Créer le compte", command=self.on_register).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(btns, text="Retour", command=lambda: self.app.show_page("Login")).grid(row=0, column=1)

        self.msg = ttk.Label(self, text="", style="Muted.TLabel")
        self.msg.grid(row=3, column=0, sticky="w", pady=(12, 0))

        self.username.focus_set()
        self.confirm.bind("<Return>", lambda _e: self.on_register())

    def on_register(self):
        u = self.username.get().strip()
        p = self.password.get()
        c = self.confirm.get()
        sub = self.subscription.get()

        res = self.auth.register(u, p, c, sub)
        self.msg.config(text=res.message)

        if res.ok and res.user:
            self.app.set_current_user(res.user)
            self.app.show_page("UserHome")
