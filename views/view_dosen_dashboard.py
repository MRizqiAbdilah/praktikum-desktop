import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from model.User import User
from views.theme import COLORS


MEETINGS = [
    (1, "Kontrak Kuliah", "Aturan kelas, penilaian, dan rencana pembelajaran."),
    (2, "Pengantar Materi", "Pengenalan konsep dasar dan ruang lingkup mata kuliah."),
    (3, "Materi 1", "Pembahasan topik inti pertama."),
    (4, "Materi 2", "Pendalaman topik inti pertama dengan contoh kasus."),
    (5, "Materi 3", "Pembahasan topik inti kedua."),
    (6, "Praktikum 1", "Latihan terarah berdasarkan materi sebelumnya."),
    (7, "Review", "Penguatan materi sebelum evaluasi tengah semester."),
    (8, "UTS", "Evaluasi tengah semester."),
    (9, "Materi 4", "Pembahasan topik lanjutan setelah UTS."),
    (10, "Materi 5", "Studi kasus dan diskusi terstruktur."),
    (11, "Praktikum 2", "Latihan penerapan konsep lanjutan."),
    (12, "Materi 6", "Integrasi beberapa topik utama."),
    (13, "Presentasi", "Presentasi tugas atau studi kasus mahasiswa."),
    (14, "Review Akhir", "Penguatan materi sebelum evaluasi akhir."),
    (15, "Kuis/Tugas", "Evaluasi tambahan dan pembahasan tugas."),
    (16, "UAS", "Evaluasi akhir semester."),
]


class DosenDashboard:
    def __init__(self, root, user, on_logout, logout_text="Logout"):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.logout_text = logout_text
        self.attendance_vars = {}
        self.selected_meeting = 1
        self.selected_course = None

        self.root.title("Dashboard Dosen")
        self.root.geometry("1180x700")

        self.build_course_list()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def build_course_list(self):
        self.clear()
        container = ttk.Frame(self.root, padding=24)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(
            header,
            text=f"Dashboard Dosen - {self.user['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text=self.logout_text, command=self.on_logout).pack(side=tk.RIGHT)

        ttk.Label(
            container,
            text="Matakuliah yang Diampu",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        columns = ("kode", "nama", "jumlah")
        table = ttk.Treeview(container, columns=columns, show="headings", height=14)
        table.heading("kode", text="Kode")
        table.heading("nama", text="Matakuliah")
        table.heading("jumlah", text="Jumlah Mahasiswa")
        table.column("kode", width=100, anchor=tk.CENTER)
        table.column("nama", width=360)
        table.column("jumlah", width=150, anchor=tk.CENTER)
        table.pack(fill=tk.BOTH, expand=True)

        courses = User.get_courses_by_dosen(self.user["id"])
        course_by_item = {}
        for course in courses:
            item_id = table.insert(
                "",
                tk.END,
                values=(course["kode"], course["nama"], course["jumlah_mahasiswa"]),
            )
            course_by_item[item_id] = course

        action_frame = ttk.Frame(container)
        action_frame.pack(fill=tk.X, pady=(14, 0))

        ttk.Button(
            action_frame,
            text="Buka Matakuliah",
            command=lambda: self.open_selected_course(table, course_by_item),
            style="Primary.TButton",
        ).pack(side=tk.RIGHT)

        table.bind(
            "<Double-1>",
            lambda event: self.open_selected_course(table, course_by_item),
        )

    def open_selected_course(self, table, course_by_item):
        selected = table.selection()
        if not selected:
            messagebox.showwarning(
                "Pilih Matakuliah",
                "Pilih salah satu matakuliah terlebih dahulu.",
            )
            return

        self.build_attendance_form(course_by_item[selected[0]])

    def build_attendance_form(self, course):
        self.clear()
        self.attendance_vars = {}
        self.selected_course = course

        container = ttk.Frame(self.root, padding=24)
        container.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(container)
        header.pack(fill=tk.X, pady=(0, 16))

        ttk.Label(
            header,
            text=f"{course['kode']} - {course['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Kembali", command=self.build_course_list).pack(
            side=tk.RIGHT,
            padx=(8, 0),
        )
        ttk.Button(header, text=self.logout_text, command=self.on_logout).pack(side=tk.RIGHT)

        students = User.get_course_students(course["id"])
        ttk.Label(
            container,
            text=f"Jumlah mahasiswa: {len(students)}",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 12))

        paned = ttk.PanedWindow(container, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        meeting_panel = ttk.Frame(paned, padding=(0, 0, 14, 0), width=280)
        attendance_panel = ttk.Frame(paned, padding=(14, 0, 0, 0))
        paned.add(meeting_panel, weight=1)
        paned.add(attendance_panel, weight=4)

        ttk.Label(
            meeting_panel,
            text="Pertemuan",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        meeting_columns = ("pertemuan", "materi")
        self.meeting_table = ttk.Treeview(
            meeting_panel,
            columns=meeting_columns,
            show="headings",
            height=16,
        )
        self.meeting_table.heading("pertemuan", text="Ke")
        self.meeting_table.heading("materi", text="Materi")
        self.meeting_table.column("pertemuan", width=40, anchor=tk.CENTER)
        self.meeting_table.column("materi", width=170)
        self.meeting_table.pack(fill=tk.BOTH, expand=True)

        self.meetings = User.get_course_meetings(course["id"])
        self.meeting_by_item = {}
        for meeting in self.meetings:
            item_id = self.meeting_table.insert(
                "",
                tk.END,
                values=(meeting["pertemuan"], meeting["materi"]),
            )
            self.meeting_by_item[item_id] = meeting
            if meeting["pertemuan"] == self.selected_meeting:
                self.meeting_table.selection_set(item_id)

        self.attendance_panel = attendance_panel
        self.students = students
        self.tanggal_var = tk.StringVar(value=date.today().isoformat())
        self.meeting_title_var = tk.StringVar()
        self.materi_var = tk.StringVar()
        self.file_var = tk.StringVar()
        self.autosave_status_var = tk.StringVar(value="")
        self._suspend_autosave = False

        self.meeting_table.bind("<ButtonRelease-1>", self.on_meeting_selected)
        self.render_attendance_panel()

    def on_meeting_selected(self, _event=None):
        selected = self.meeting_table.selection()
        if not selected:
            return

        meeting = self.meeting_by_item[selected[0]]
        self.selected_meeting = meeting["pertemuan"]
        self.render_attendance_panel()

    def render_attendance_panel(self):
        for widget in self.attendance_panel.winfo_children():
            widget.destroy()

        meeting = self.get_selected_meeting()
        self.meeting_title_var.set(
            f"Pertemuan {meeting['pertemuan']} - {meeting['materi']}"
        )
        self.materi_var.set(meeting["materi"])
        self.file_var.set(meeting["file_pendukung"] or "")
        self.attendance_vars = {}

        top = ttk.Frame(self.attendance_panel)
        top.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(
            top,
            textvariable=self.meeting_title_var,
            style="Section.TLabel",
        ).pack(side=tk.LEFT)

        date_frame = ttk.Frame(top)
        date_frame.pack(side=tk.RIGHT)
        ttk.Label(date_frame, text="Tanggal").pack(side=tk.LEFT)
        ttk.Entry(date_frame, width=14, textvariable=self.tanggal_var).pack(
            side=tk.LEFT,
            padx=(8, 0),
        )

        editor = ttk.Frame(self.attendance_panel, padding=16, style="Card.TFrame")
        editor.pack(fill=tk.X, pady=(0, 14))

        ttk.Label(
            editor,
            text="Materi Pertemuan",
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(editor, textvariable=self.materi_var).grid(
            row=1,
            column=0,
            sticky=tk.EW,
            pady=(6, 12),
        )

        ttk.Label(
            editor,
            text="Deskripsi",
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=2, column=0, sticky=tk.W)
        self.deskripsi_text = tk.Text(
            editor,
            height=4,
            wrap=tk.WORD,
            bg=COLORS["surface"],
            fg=COLORS["text"],
            insertbackground=COLORS["green"],
            relief=tk.SOLID,
            borderwidth=1,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["green"],
            font=("Segoe UI", 10),
        )
        self.deskripsi_text.insert("1.0", meeting["deskripsi"] or "")
        self.deskripsi_text.grid(row=3, column=0, sticky=tk.EW, pady=(6, 12))

        file_frame = ttk.Frame(editor, style="Surface.TFrame")
        file_frame.grid(row=4, column=0, sticky=tk.EW)
        ttk.Label(
            file_frame,
            text="File Materi/Pendukung",
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor=tk.W)
        file_input = ttk.Frame(file_frame, style="Surface.TFrame")
        file_input.pack(fill=tk.X, pady=(6, 0))
        ttk.Entry(file_input, textvariable=self.file_var).pack(
            side=tk.LEFT,
            fill=tk.X,
            expand=True,
        )
        ttk.Button(file_input, text="Pilih File", command=self.choose_file).pack(
            side=tk.LEFT,
            padx=(8, 0),
        )
        ttk.Button(
            file_input,
            text="Simpan Pertemuan",
            style="Primary.TButton",
            command=self.save_meeting,
        ).pack(side=tk.LEFT, padx=(8, 0))
        editor.columnconfigure(0, weight=1)

        attendance_card = ttk.Frame(
            self.attendance_panel,
            padding=16,
            style="Card.TFrame",
        )
        attendance_card.pack(fill=tk.BOTH, expand=True)

        attendance_header = ttk.Frame(attendance_card, style="Surface.TFrame")
        attendance_header.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(
            attendance_header,
            text="Absensi Mahasiswa",
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(side=tk.LEFT)

        action_group = ttk.Frame(attendance_header, style="Surface.TFrame")
        action_group.pack(side=tk.RIGHT)
        ttk.Button(
            action_group,
            text="Simpan Absensi",
            style="Primary.TButton",
            command=self.save_current_attendance,
        ).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(
            action_group,
            text="Semua Hadir",
            command=lambda: self.set_all_status("hadir"),
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            action_group,
            text="Semua Alpha",
            command=lambda: self.set_all_status("alpha"),
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            action_group,
            text="Semua Sakit/Izin",
            command=lambda: self.set_all_status("izin/sakit"),
        ).pack(side=tk.LEFT)

        table_header = ttk.Frame(attendance_card, style="Surface.TFrame")
        table_header.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(
            table_header,
            text="Mahasiswa",
            width=34,
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT)
        ttk.Label(
            table_header,
            text="Username",
            width=20,
            anchor=tk.CENTER,
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT)
        ttk.Label(
            table_header,
            text="Status",
            width=18,
            anchor=tk.CENTER,
            style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        ).pack(side=tk.LEFT)

        canvas = tk.Canvas(
            attendance_card,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        attendance_scroll = ttk.Scrollbar(
            attendance_card,
            orient=tk.VERTICAL,
            command=canvas.yview,
        )
        rows = ttk.Frame(canvas, style="Surface.TFrame")
        window_id = canvas.create_window((0, 0), window=rows, anchor=tk.NW)

        def update_scroll_region(_event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_rows(event):
            canvas.itemconfigure(window_id, width=event.width)

        rows.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", resize_rows)
        canvas.configure(yscrollcommand=attendance_scroll.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        attendance_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        ttk.Style().configure(
            "Attendance.TRadiobutton",
            background=COLORS["surface"],
            foreground=COLORS["text"],
        )

        saved_attendance = User.get_attendance_for_meeting(
            self.selected_course["id"],
            self.selected_meeting,
        )
        for student in self.students:
            status = saved_attendance.get(student["id"], "hadir")
            self.create_attendance_row(rows, student, status)

        footer = ttk.Frame(self.attendance_panel)
        footer.pack(fill=tk.X, pady=(8, 0))

        ttk.Label(
            footer,
            textvariable=self.autosave_status_var,
            foreground=COLORS["muted"],
        ).pack(side=tk.LEFT)

    def get_selected_meeting(self):
        for meeting in self.meetings:
            if meeting["pertemuan"] == self.selected_meeting:
                return meeting
        return self.meetings[0]

    def choose_file(self):
        filename = filedialog.askopenfilename(title="Pilih file materi")
        if filename:
            self.file_var.set(filename)

    def save_meeting(self):
        materi = self.materi_var.get().strip()
        deskripsi = self.deskripsi_text.get("1.0", tk.END).strip()
        file_pendukung = self.file_var.get().strip()

        if not materi:
            messagebox.showerror("Materi Kosong", "Judul materi wajib diisi.")
            return

        User.save_course_meeting(
            self.selected_course["id"],
            self.selected_meeting,
            materi,
            deskripsi,
            file_pendukung,
        )
        self.meetings = User.get_course_meetings(self.selected_course["id"])
        self.refresh_meeting_table()
        self.meeting_title_var.set(f"Pertemuan {self.selected_meeting} - {materi}")
        messagebox.showinfo("Berhasil", "Data pertemuan berhasil disimpan.")

    def refresh_meeting_table(self):
        self.meeting_by_item = {}
        for item_id in self.meeting_table.get_children():
            self.meeting_table.delete(item_id)

        for meeting in self.meetings:
            item_id = self.meeting_table.insert(
                "",
                tk.END,
                values=(meeting["pertemuan"], meeting["materi"]),
            )
            self.meeting_by_item[item_id] = meeting
            if meeting["pertemuan"] == self.selected_meeting:
                self.meeting_table.selection_set(item_id)

    def create_attendance_row(self, parent, student, status):
        row = ttk.Frame(parent, padding=(8, 8), style="Surface.TFrame")
        row.pack(fill=tk.X)

        ttk.Label(
            row,
            text=student["nama"],
            width=34,
            style="Surface.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Label(
            row,
            text=student["username"],
            width=20,
            anchor=tk.CENTER,
            style="Surface.TLabel",
            foreground=COLORS["muted"],
        ).pack(side=tk.LEFT)

        status_var = tk.StringVar(value=status)
        self.attendance_vars[student["id"]] = status_var

        status_frame = ttk.Frame(row, style="Surface.TFrame")
        status_frame.pack(side=tk.LEFT)
        for value, label in (
            ("hadir", "Hadir"),
            ("alpha", "Alpha"),
            ("izin/sakit", "Sakit/Izin"),
        ):
            ttk.Radiobutton(
                status_frame,
                text=label,
                value=value,
                variable=status_var,
                style="Attendance.TRadiobutton",
            ).pack(side=tk.LEFT, padx=(0, 14))

    def set_all_status(self, status):
        for status_var in self.attendance_vars.values():
            status_var.set(status)

    def save_current_attendance(self):
        self.save_attendance(
            self.selected_course["id"],
            self.selected_meeting,
            self.tanggal_var.get().strip(),
        )

    def save_attendance(self, matakuliah_id, pertemuan, tanggal):
        if not tanggal:
            messagebox.showerror("Tanggal Kosong", "Tanggal absensi wajib diisi.")
            return

        attendance_map = {
            mahasiswa_id: status_var.get()
            for mahasiswa_id, status_var in self.attendance_vars.items()
        }
        try:
            User.save_attendance(matakuliah_id, pertemuan, tanggal, attendance_map)
        except Exception as error:
            messagebox.showerror(
                "Gagal Menyimpan",
                f"Absensi belum berhasil disimpan. Detail: {error}",
            )
            return

        self.autosave_status_var.set("Absensi terakhir berhasil disimpan.")
        messagebox.showinfo("Berhasil", "Absensi berhasil disimpan.")

    def format_status(self, status):
        labels = {
            "hadir": "Hadir",
            "alpha": "Alpha",
            "izin/sakit": "Sakit/Izin",
        }
        return labels.get(status, status or "-")
