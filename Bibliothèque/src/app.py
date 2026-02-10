
import tkinter as tk
from tkinter import ttk

from .views import (
    LoginView,
    RegisterView,
    UserHomeView,
    CatalogView,
    MyLoansView,
    PenaltiesView,
    AdminView,
)


class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Biblio - Gestion de bibliothèque")
        self.geometry("1000x650")
        self.minsize(900, 600)

        self._setup_style()

        self.container = ttk.Frame(self, padding=12, style="App.TFrame")
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        self.current_user = None  #objet User (ou None)

        self._build_pages()
        self.show_page("Login")

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        bg = "#f2f3f5"
        card = "#ffffff"
        text_muted = "#5b6470"

        self.configure(bg=bg)

        style.configure("App.TFrame", background=bg)
        style.configure("TFrame", background=bg)
        style.configure("TLabel", background=bg)
        style.configure("Muted.TLabel", foreground=text_muted)
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#1f2937")
        style.configure("Card.TFrame", background=card, relief="solid", borderwidth=1)
        style.configure("TEntry", padding=6)
        style.configure("TButton", padding=8)

    def register_page(self, name: str, frame: ttk.Frame):
        self.pages[name] = frame
        frame.grid(row=0, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

    def _is_admin(self) -> bool:
        return bool(self.current_user and getattr(self.current_user, "is_admin", False))

    def show_page(self, name: str):

        #securité: page adminn interdite si ce n'est pas admin
        if name == "Admin" and not self._is_admin():
            #message sur accueil si possible
            home = self.pages.get("UserHome")
            if home and hasattr(home, "badge"):
                try:
                    home.badge.config(text="Accès refusé : administrateur uniquement.")
                except Exception:
                    pass

            if self.current_user:
                name = "UserHome"
            else:
                name = "Login"

        page = self.pages.get(name)
        if page is None:
            raise ValueError(f"Page inconnue: {name}")
        page.tkraise()


        if name == "Catalog":
            p = self.pages.get("Catalog")
            if p:
                p.reload_from_db()
        elif name == "MyLoans":
            p = self.pages.get("MyLoans")
            if p:
                p.refresh()
        elif name == "Penalties":
            p = self.pages.get("Penalties")
            if p:
                p.refresh()
        elif name == "UserHome":
            p = self.pages.get("UserHome")
            if p and hasattr(p, "refresh_badge"):
                p.refresh_badge()
        elif name == "Admin":
            p = self.pages.get("Admin")
            if p and hasattr(p, "reload_copies"):
                p.reload_copies()

    def set_current_user(self, user):
        self.current_user = user
        home = self.pages.get("UserHome")
        if home:
            home.set_user(user.username if user else "")

    def _build_pages(self):
        self.register_page("Login", LoginView(self.container, self))
        self.register_page("Register", RegisterView(self.container, self))
        self.register_page("UserHome", UserHomeView(self.container, self))
        self.register_page("Catalog", CatalogView(self.container, self))
        self.register_page("MyLoans", MyLoansView(self.container, self))
        self.register_page("Penalties", PenaltiesView(self.container, self))
        self.register_page("Admin", AdminView(self.container, self))
