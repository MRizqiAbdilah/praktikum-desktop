import re
import tkinter as tk
from tkinter import ttk

from model.User import User
from views.theme import COLORS


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class RegisterView:
    def __init__(self, root, on_register_success, on_back):
        self.root = root
        self.on_register_success = on_register_success
        self.on_back = on_back

        self.root.title("Register Mahasiswa")
        self.root.geometry("460x470")

        self.username_var = tk.StringVar()
        self.email_var = tk.StringVar()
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
            text="Register",
            style="Title.TLabel",
            background=COLORS["surface"],
        ).pack(anchor=tk.W)
        ttk.Label(
            container,
            text="Akun baru otomatis dibuat sebagai mahasiswa.",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(anchor=tk.W, pady=(4, 24))

        ttk.Label(container, text="Username", style="Surface.TLabel").pack(anchor=tk.W)
        username_entry = ttk.Entry(container, textvariable=self.username_var)
        username_entry.pack(fill=tk.X, pady=(6, 14))
        username_entry.focus_set()

        ttk.Label(container, text="Email", style="Surface.TLabel").pack(anchor=tk.W)
        ttk.Entry(container, textvariable=self.email_var).pack(
            fill=tk.X,
            pady=(6, 14),
        )

        ttk.Label(container, text="Password", style="Surface.TLabel").pack(anchor=tk.W)
        ttk.Entry(
            container,
            textvariable=self.password_var,
            show="*",
        ).pack(fill=tk.X, pady=(6, 10))

        ttk.Label(
            container,
            textvariable=self.error_var,
            style="Danger.TLabel",
            background=COLORS["surface"],
            wraplength=340,
        ).pack(anchor=tk.W, pady=(0, 14))

        ttk.Button(
            container,
            text="Register",
            command=self.handle_register,
            style="Primary.TButton",
        ).pack(fill=tk.X, pady=(0, 10))
        ttk.Button(container, text="Kembali ke Login", command=self.on_back).pack(
            fill=tk.X,
        )

        self.root.bind("<Return>", lambda event: self.handle_register())

    def validate(self):
        username = self.username_var.get().strip()
        email = self.email_var.get().strip().lower()
        password = self.password_var.get()

        if not username:
            return None, None, None, "Username wajib diisi."
        if len(username) < 4:
            return None, None, None, "Username minimal 4 karakter."
        if not username.replace("_", "").isalnum():
            return None, None, None, (
                "Username hanya boleh berisi huruf, angka, dan underscore."
            )
        if not email:
            return None, None, None, "Email wajib diisi."
        if not EMAIL_PATTERN.match(email):
            return None, None, None, "Format email tidak valid."
        if not password:
            return None, None, None, "Password wajib diisi."
        if len(password) < 6:
            return None, None, None, "Password minimal 6 karakter."

        return username, email, password, ""

    def handle_register(self):
        username, email, password, error = self.validate()
        if error:
            self.error_var.set(error)
            return

        try:
            user = User.register(username, email, password)
        except ValueError as error:
            self.error_var.set(str(error))
            return

        self.error_var.set("")
        self.on_register_success(user)
