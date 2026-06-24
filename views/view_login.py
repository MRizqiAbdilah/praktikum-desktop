import tkinter as tk
from tkinter import ttk

from model.User import User
from views.theme import COLORS


class LoginView:
    def __init__(self, root, on_login_success, on_register):
        self.root = root
        self.on_login_success = on_login_success
        self.on_register = on_register

        self.root.title("Login Absensi")
        self.root.geometry("460x390")

        self.identifier_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.error_var = tk.StringVar()

        self.build()

    def build(self):
        outer = ttk.Frame(self.root, padding=28)
        outer.pack(fill=tk.BOTH, expand=True)

        container = ttk.Frame(outer, padding=28, style="Surface.TFrame")
        container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            container,
            text="Aplikasi Absensi",
            style="Title.TLabel",
            background=COLORS["surface"],
        ).pack(anchor=tk.W)
        ttk.Label(
            container,
            text="Masuk dengan username/email dan password.",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(anchor=tk.W, pady=(4, 24))

        ttk.Label(container, text="Username atau Email", style="Surface.TLabel").pack(anchor=tk.W)
        username_entry = ttk.Entry(container, textvariable=self.identifier_var)
        username_entry.pack(fill=tk.X, pady=(6, 14))
        username_entry.focus_set()

        ttk.Label(container, text="Password", style="Surface.TLabel").pack(anchor=tk.W)
        password_entry = ttk.Entry(
            container,
            textvariable=self.password_var,
            show="*",
        )
        password_entry.pack(fill=tk.X, pady=(6, 10))

        ttk.Label(
            container,
            textvariable=self.error_var,
            style="Danger.TLabel",
            background=COLORS["surface"],
            wraplength=340,
        ).pack(anchor=tk.W, pady=(0, 14))

        ttk.Button(
            container,
            text="Login",
            command=self.handle_login,
            style="Primary.TButton",
        ).pack(
            fill=tk.X,
            pady=(0, 10),
        )
        ttk.Button(
            container,
            text="Buat akun mahasiswa",
            command=self.on_register,
        ).pack(fill=tk.X)

        self.root.bind("<Return>", lambda event: self.handle_login())

    def validate(self):
        identifier = self.identifier_var.get().strip()
        password = self.password_var.get()

        if not identifier:
            return None, None, "Username atau email wajib diisi."
        if not password:
            return None, None, "Password wajib diisi."
        if len(password) < 6:
            return None, None, "Password minimal 6 karakter."

        return identifier, password, ""

    def handle_login(self):
        identifier, password, error = self.validate()
        if error:
            self.error_var.set(error)
            return

        user = User.login(identifier, password)
        if not user:
            self.error_var.set(
                "Login gagal. Pastikan username/email dan password sudah benar."
            )
            return

        self.error_var.set("")
        self.on_login_success(user)
