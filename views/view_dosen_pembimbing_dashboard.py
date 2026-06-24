import tkinter as tk
from tkinter import messagebox, ttk

from model.User import User


class DosenPembimbingDashboard:
    def __init__(self, root, user, on_logout, logout_text="Logout"):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.logout_text = logout_text
        self.request_by_item = {}

        self.root.title("Dashboard Dosen Pembimbing")
        self.root.geometry("900x520")

        self.build()

    def build(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        container = ttk.Frame(self.root, padding=24)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(
            header,
            text=f"Dosen Pembimbing - {self.user['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text=self.logout_text, command=self.on_logout).pack(side=tk.RIGHT)

        ttk.Label(
            container,
            text="Pengajuan KRS Menunggu Persetujuan",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        columns = ("mahasiswa", "matakuliah", "dosen", "tanggal")
        self.table = ttk.Treeview(container, columns=columns, show="headings", height=13)
        self.table.heading("mahasiswa", text="Mahasiswa")
        self.table.heading("matakuliah", text="Matakuliah")
        self.table.heading("dosen", text="Dosen Pengampu")
        self.table.heading("tanggal", text="Tanggal Pengajuan")
        self.table.column("mahasiswa", width=190)
        self.table.column("matakuliah", width=230)
        self.table.column("dosen", width=180)
        self.table.column("tanggal", width=150, anchor=tk.CENTER)
        self.table.pack(fill=tk.BOTH, expand=True)

        action_frame = ttk.Frame(container)
        action_frame.pack(fill=tk.X, pady=(14, 0))

        ttk.Button(
            action_frame,
            text="Tolak",
            command=lambda: self.decide_selected("rejected"),
            style="Danger.TButton",
        ).pack(side=tk.RIGHT, padx=(8, 0))
        ttk.Button(
            action_frame,
            text="ACC",
            command=lambda: self.decide_selected("approved"),
            style="Primary.TButton",
        ).pack(side=tk.RIGHT)

        self.load_requests()

    def load_requests(self):
        self.request_by_item = {}
        for item_id in self.table.get_children():
            self.table.delete(item_id)

        for request in User.get_krs_requests("pending", self.user["id"]):
            item_id = self.table.insert(
                "",
                tk.END,
                values=(
                    f"{request['mahasiswa']} ({request['username']})",
                    f"{request['kode']} - {request['matakuliah']}",
                    request["dosen_pengampu"],
                    request["created_at"],
                ),
            )
            self.request_by_item[item_id] = request

    def decide_selected(self, decision):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Pilih Pengajuan",
                "Pilih satu pengajuan KRS terlebih dahulu.",
            )
            return

        request = self.request_by_item[selected[0]]
        catatan = "Disetujui dosen pembimbing"
        if decision == "rejected":
            catatan = "Ditolak dosen pembimbing"

        User.decide_krs(request["id"], decision, catatan)
        messagebox.showinfo("Berhasil", "Keputusan KRS berhasil disimpan.")
        self.load_requests()
