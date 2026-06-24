import tkinter as tk
from tkinter import messagebox, ttk

from model.User import User
from views.theme import COLORS


class MahasiswaDashboard:
    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.course_by_item = {}
        self.enrolled_course_by_item = {}
        self.meeting_by_item = {}

        self.root.title("Dashboard Mahasiswa")
        self.root.geometry("980x620")

        self.build()

    def build(self):
        container = ttk.Frame(self.root, padding=24)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(
            header,
            text=f"Halo, {self.user['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT)

        notebook = ttk.Notebook(container)
        notebook.pack(fill=tk.BOTH, expand=True)

        attendance_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        courses_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        krs_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        notebook.add(attendance_tab, text="Absensi")
        notebook.add(courses_tab, text="Matakuliah Saya")
        notebook.add(krs_tab, text="KRS")

        self.build_attendance_tab(attendance_tab)
        self.build_courses_tab(courses_tab)
        self.build_krs_tab(krs_tab)

    def build_attendance_tab(self, parent):
        summary = User.get_mahasiswa_summary(self.user["id"])
        card_frame = ttk.Frame(parent)
        card_frame.pack(fill=tk.X, pady=(0, 20))

        self.create_score_card(card_frame, "Hadir", summary["hadir"], "#137333")
        self.create_score_card(card_frame, "Alpha", summary["alpha"], "#b3261e")
        self.create_score_card(
            card_frame,
            "Sakit/Izin",
            summary["izin_sakit"],
            "#9a6700",
        )

        ttk.Label(
            parent,
            text="Riwayat Absensi",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        columns = ("tanggal", "matakuliah", "dosen", "keterangan")
        table = ttk.Treeview(parent, columns=columns, show="headings", height=12)
        table.heading("tanggal", text="Tanggal")
        table.heading("matakuliah", text="Matakuliah")
        table.heading("dosen", text="Dosen Pengampu")
        table.heading("keterangan", text="Keterangan")

        table.column("tanggal", width=110, anchor=tk.CENTER)
        table.column("matakuliah", width=220)
        table.column("dosen", width=180)
        table.column("keterangan", width=160, anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=table.yview)
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        for item in User.get_mahasiswa_riwayat(self.user["id"]):
            table.insert(
                "",
                tk.END,
                values=(
                    item["tanggal"],
                    item["matakuliah"] or "-",
                    item["dosen_pengampu"] or "-",
                    self.format_status(item["status"]),
                ),
            )

    def build_courses_tab(self, parent):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        course_panel = ttk.Frame(paned, padding=(0, 0, 12, 0), width=340)
        detail_panel = ttk.Frame(paned, padding=(12, 0, 0, 0))
        paned.add(course_panel, weight=1)
        paned.add(detail_panel, weight=2)

        ttk.Label(
            course_panel,
            text="Matakuliah Diambil",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        course_columns = ("kode", "matakuliah")
        self.enrolled_course_table = ttk.Treeview(
            course_panel,
            columns=course_columns,
            show="headings",
            height=14,
        )
        self.enrolled_course_table.heading("kode", text="Kode")
        self.enrolled_course_table.heading("matakuliah", text="Matakuliah")
        self.enrolled_course_table.column("kode", width=80, anchor=tk.CENTER)
        self.enrolled_course_table.column("matakuliah", width=220)
        self.enrolled_course_table.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            detail_panel,
            text="Pertemuan dan Materi",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        meeting_columns = ("pertemuan", "materi")
        self.meeting_table = ttk.Treeview(
            detail_panel,
            columns=meeting_columns,
            show="headings",
            height=8,
        )
        self.meeting_table.heading("pertemuan", text="Ke")
        self.meeting_table.heading("materi", text="Materi")
        self.meeting_table.column("pertemuan", width=60, anchor=tk.CENTER)
        self.meeting_table.column("materi", width=360)
        self.meeting_table.pack(fill=tk.X)

        detail_card = ttk.Frame(detail_panel, padding=16, style="Card.TFrame")
        detail_card.pack(fill=tk.BOTH, expand=True, pady=(14, 0))

        self.meeting_title_var = tk.StringVar(value="Pilih pertemuan")
        self.meeting_file_var = tk.StringVar(value="-")
        ttk.Label(
            detail_card,
            textvariable=self.meeting_title_var,
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor=tk.W)

        ttk.Label(
            detail_card,
            text="Deskripsi",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(anchor=tk.W, pady=(14, 4))
        self.meeting_description = tk.Text(
            detail_card,
            height=7,
            wrap=tk.WORD,
            bg=COLORS["surface"],
            fg=COLORS["text"],
            relief=tk.SOLID,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            font=("Segoe UI", 10),
        )
        self.meeting_description.pack(fill=tk.BOTH, expand=True)
        self.meeting_description.configure(state=tk.DISABLED)

        ttk.Label(
            detail_card,
            text="File Pendukung",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(anchor=tk.W, pady=(14, 4))
        ttk.Label(
            detail_card,
            textvariable=self.meeting_file_var,
            style="Surface.TLabel",
            wraplength=520,
        ).pack(anchor=tk.W)

        self.enrolled_course_table.bind("<ButtonRelease-1>", self.on_course_selected)
        self.meeting_table.bind("<ButtonRelease-1>", self.on_meeting_selected)
        self.load_enrolled_courses()

    def load_enrolled_courses(self):
        self.enrolled_course_by_item = {}
        for item_id in self.enrolled_course_table.get_children():
            self.enrolled_course_table.delete(item_id)

        for course in User.get_enrolled_courses_for_mahasiswa(self.user["id"]):
            item_id = self.enrolled_course_table.insert(
                "",
                tk.END,
                values=(course["kode"], course["nama"]),
            )
            self.enrolled_course_by_item[item_id] = course

    def on_course_selected(self, _event=None):
        selected = self.enrolled_course_table.selection()
        if not selected:
            return

        course = self.enrolled_course_by_item[selected[0]]
        self.meeting_by_item = {}
        for item_id in self.meeting_table.get_children():
            self.meeting_table.delete(item_id)

        for meeting in User.get_course_meetings(course["id"]):
            item_id = self.meeting_table.insert(
                "",
                tk.END,
                values=(meeting["pertemuan"], meeting["materi"]),
            )
            self.meeting_by_item[item_id] = meeting

        self.clear_meeting_detail()

    def on_meeting_selected(self, _event=None):
        selected = self.meeting_table.selection()
        if not selected:
            return

        meeting = self.meeting_by_item[selected[0]]
        self.meeting_title_var.set(
            f"Pertemuan {meeting['pertemuan']} - {meeting['materi']}"
        )
        self.meeting_description.configure(state=tk.NORMAL)
        self.meeting_description.delete("1.0", tk.END)
        self.meeting_description.insert("1.0", meeting["deskripsi"] or "-")
        self.meeting_description.configure(state=tk.DISABLED)
        self.meeting_file_var.set(meeting["file_pendukung"] or "-")

    def clear_meeting_detail(self):
        self.meeting_title_var.set("Pilih pertemuan")
        self.meeting_description.configure(state=tk.NORMAL)
        self.meeting_description.delete("1.0", tk.END)
        self.meeting_description.configure(state=tk.DISABLED)
        self.meeting_file_var.set("-")

    def build_krs_tab(self, parent):
        ttk.Label(
            parent,
            text="Daftar Matakuliah",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        columns = ("kode", "matakuliah", "dosen", "status")
        self.krs_table = ttk.Treeview(parent, columns=columns, show="headings", height=12)
        self.krs_table.heading("kode", text="Kode")
        self.krs_table.heading("matakuliah", text="Matakuliah")
        self.krs_table.heading("dosen", text="Dosen Pengampu")
        self.krs_table.heading("status", text="Status KRS")
        self.krs_table.column("kode", width=90, anchor=tk.CENTER)
        self.krs_table.column("matakuliah", width=240)
        self.krs_table.column("dosen", width=180)
        self.krs_table.column("status", width=130, anchor=tk.CENTER)
        self.krs_table.pack(fill=tk.BOTH, expand=True)

        action_frame = ttk.Frame(parent)
        action_frame.pack(fill=tk.X, pady=(14, 0))

        ttk.Button(
            action_frame,
            text="Ajukan Matakuliah",
            command=self.request_selected_course,
        ).pack(side=tk.RIGHT)

        self.load_krs_courses()

    def load_krs_courses(self):
        self.course_by_item = {}
        for item_id in self.krs_table.get_children():
            self.krs_table.delete(item_id)

        for course in User.get_available_courses_for_mahasiswa(self.user["id"]):
            item_id = self.krs_table.insert(
                "",
                tk.END,
                values=(
                    course["kode"],
                    course["nama"],
                    course["dosen_pengampu"],
                    self.format_krs_status(course["status"]),
                ),
            )
            self.course_by_item[item_id] = course

    def request_selected_course(self):
        selected = self.krs_table.selection()
        if not selected:
            messagebox.showwarning(
                "Pilih Matakuliah",
                "Pilih salah satu matakuliah terlebih dahulu.",
            )
            return

        course = self.course_by_item[selected[0]]
        if course["status"] == "approved":
            messagebox.showinfo(
                "Sudah Terdaftar",
                "Matakuliah ini sudah disetujui dan masuk KRS Anda.",
            )
            return
        if course["status"] == "pending":
            messagebox.showinfo(
                "Menunggu ACC",
                "Pengajuan matakuliah ini masih menunggu dosen pembimbing.",
            )
            return

        try:
            User.request_krs(self.user["id"], course["id"])
        except ValueError as error:
            messagebox.showerror("Pengajuan Gagal", str(error))
            return

        messagebox.showinfo(
            "Pengajuan Terkirim",
            "Pengajuan KRS berhasil dikirim ke dosen pembimbing.",
        )
        self.load_krs_courses()

    def create_score_card(self, parent, title, value, color):
        frame = ttk.Frame(parent, padding=16, style="Card.TFrame")
        frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))

        ttk.Label(
            frame,
            text=title,
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(anchor=tk.W)
        ttk.Label(
            frame,
            text=str(value),
            style="Surface.TLabel",
            font=("Segoe UI", 24, "bold"),
            foreground=color,
        ).pack(anchor=tk.W, pady=(8, 0))

    def format_status(self, status):
        labels = {
            "hadir": "Hadir",
            "alpha": "Alpha",
            "izin/sakit": "Sakit/Izin",
        }
        return labels.get(status, status or "-")

    def format_krs_status(self, status):
        labels = {
            "belum diajukan": "Belum Diajukan",
            "pending": "Menunggu ACC",
            "approved": "Disetujui",
            "rejected": "Ditolak",
        }
        return labels.get(status, status or "-")
