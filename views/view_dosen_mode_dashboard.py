import tkinter as tk
from tkinter import ttk

from views.theme import COLORS


class DosenModeDashboard:
    def __init__(self, root, user, on_logout, on_open_pengampu, on_open_pembimbing):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.on_open_pengampu = on_open_pengampu
        self.on_open_pembimbing = on_open_pembimbing

        self.root.title("Pilih Mode Dosen")
        self.root.geometry("620x420")

        self.build()

    def build(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        container = ttk.Frame(self.root, padding=28)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 22))

        ttk.Label(
            header,
            text=f"Halo, {self.user['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT)

        ttk.Label(
            container,
            text="Pilih akses dashboard",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        mode_frame = ttk.Frame(container)
        mode_frame.pack(fill=tk.BOTH, expand=True)

        self.create_mode_card(
            mode_frame,
            "Dosen Pengampu",
            "Kelola matakuliah, materi pertemuan, dan absensi mahasiswa.",
            "Masuk sebagai Pengampu",
            self.on_open_pengampu,
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.create_mode_card(
            mode_frame,
            "Dosen Pembimbing",
            "Tinjau dan setujui pengajuan KRS mahasiswa bimbingan.",
            "Masuk sebagai Pembimbing",
            self.on_open_pembimbing,
        ).pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))

    def create_mode_card(self, parent, title, description, button_text, command):
        card = ttk.Frame(parent, padding=18, style="Card.TFrame")
        ttk.Label(
            card,
            text=title,
            style="Surface.TLabel",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor=tk.W)
        ttk.Label(
            card,
            text=description,
            style="Surface.TLabel",
            foreground=COLORS["muted"],
            wraplength=230,
        ).pack(anchor=tk.W, pady=(10, 22))
        ttk.Button(
            card,
            text=button_text,
            command=command,
            style="Primary.TButton",
        ).pack(side=tk.BOTTOM, fill=tk.X)
        return card
