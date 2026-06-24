import tkinter as tk
from tkinter import messagebox, ttk

from model.User import User
from views.theme import COLORS


ROLE_LABELS = {
    "admin": "Admin",
    "dosen": "Dosen",
    "mahasiswa": "Mahasiswa",
}


class AdminDashboard:
    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout
        self.course_by_item = {}
        self.user_by_item = {}
        self.mahasiswa_by_item = {}
        self.selected_course_id = None
        self.selected_user_id = None

        self.root.title("Dashboard Admin")
        self.root.geometry("1120x680")

        self.course_code_var = tk.StringVar()
        self.course_name_var = tk.StringVar()
        self.course_lecturer_var = tk.StringVar()
        self.user_name_var = tk.StringVar()
        self.username_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.role_var = tk.StringVar(value="dosen")
        self.selected_role_var = tk.StringVar(value="dosen")
        self.advisor_var = tk.StringVar()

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
            text=f"Admin - {self.user['nama']}",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Button(header, text="Logout", command=self.on_logout).pack(side=tk.RIGHT)

        notebook = ttk.Notebook(container)
        notebook.pack(fill=tk.BOTH, expand=True)

        course_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        user_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        advisor_tab = ttk.Frame(notebook, padding=(0, 16, 0, 0))
        notebook.add(course_tab, text="Matakuliah")
        notebook.add(user_tab, text="Pengguna & Role")
        notebook.add(advisor_tab, text="Pembimbing Mahasiswa")

        self.build_course_tab(course_tab)
        self.build_user_tab(user_tab)
        self.build_advisor_tab(advisor_tab)

    def build_course_tab(self, parent):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        table_panel = ttk.Frame(paned, padding=(0, 0, 12, 0))
        form_panel = ttk.Frame(paned, padding=(12, 0, 0, 0))
        paned.add(table_panel, weight=3)
        paned.add(form_panel, weight=2)

        ttk.Label(table_panel, text="Daftar Matakuliah", style="Section.TLabel").pack(
            anchor=tk.W, pady=(0, 8)
        )

        columns = ("kode", "nama", "dosen", "jumlah")
        self.course_table = ttk.Treeview(table_panel, columns=columns, show="headings")
        self.course_table.heading("kode", text="Kode")
        self.course_table.heading("nama", text="Matakuliah")
        self.course_table.heading("dosen", text="Dosen Pengampu")
        self.course_table.heading("jumlah", text="Mahasiswa")
        self.course_table.column("kode", width=90, anchor=tk.CENTER)
        self.course_table.column("nama", width=230)
        self.course_table.column("dosen", width=190)
        self.course_table.column("jumlah", width=90, anchor=tk.CENTER)
        self.course_table.pack(fill=tk.BOTH, expand=True)
        self.course_table.bind("<ButtonRelease-1>", self.on_course_selected)

        form = ttk.Frame(form_panel, padding=16, style="Card.TFrame")
        form.pack(fill=tk.X)

        ttk.Label(
            form,
            text="Form Matakuliah",
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor=tk.W, pady=(0, 14))

        self.add_labeled_entry(form, "Kode", self.course_code_var)
        self.add_labeled_entry(form, "Nama Matakuliah", self.course_name_var)

        ttk.Label(form, text="Dosen Pengampu", style="Surface.TLabel").pack(anchor=tk.W)
        self.lecturer_combo = ttk.Combobox(
            form,
            textvariable=self.course_lecturer_var,
            state="readonly",
        )
        self.lecturer_combo.pack(fill=tk.X, pady=(6, 14))

        actions = ttk.Frame(form, style="Surface.TFrame")
        actions.pack(fill=tk.X)
        ttk.Button(
            actions,
            text="Baru",
            command=self.clear_course_form,
        ).pack(side=tk.LEFT)
        ttk.Button(
            actions,
            text="Simpan Matakuliah",
            command=self.save_course,
            style="Primary.TButton",
        ).pack(side=tk.RIGHT)

        self.load_course_options()
        self.load_courses()

    def build_user_tab(self, parent):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        table_panel = ttk.Frame(paned, padding=(0, 0, 12, 0))
        form_panel = ttk.Frame(paned, padding=(12, 0, 0, 0))
        paned.add(table_panel, weight=3)
        paned.add(form_panel, weight=2)

        ttk.Label(table_panel, text="Daftar Pengguna", style="Section.TLabel").pack(
            anchor=tk.W, pady=(0, 8)
        )

        columns = ("nama", "username", "email", "role")
        self.user_table = ttk.Treeview(table_panel, columns=columns, show="headings")
        self.user_table.heading("nama", text="Nama")
        self.user_table.heading("username", text="Username")
        self.user_table.heading("email", text="Email")
        self.user_table.heading("role", text="Role")
        self.user_table.column("nama", width=180)
        self.user_table.column("username", width=130)
        self.user_table.column("email", width=210)
        self.user_table.column("role", width=140)
        self.user_table.pack(fill=tk.BOTH, expand=True)
        self.user_table.bind("<ButtonRelease-1>", self.on_user_selected)

        create_card = ttk.Frame(form_panel, padding=16, style="Card.TFrame")
        create_card.pack(fill=tk.X)
        ttk.Label(
            create_card,
            text="Buat Pengguna",
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor=tk.W, pady=(0, 14))

        self.add_labeled_entry(create_card, "Nama", self.user_name_var)
        self.add_labeled_entry(create_card, "Username", self.username_var)
        self.add_labeled_entry(create_card, "Email", self.email_var)
        self.add_labeled_entry(create_card, "Password", self.password_var, show="*")

        ttk.Label(create_card, text="Role", style="Surface.TLabel").pack(anchor=tk.W)
        ttk.Combobox(
            create_card,
            textvariable=self.role_var,
            values=list(ROLE_LABELS.keys()),
            state="readonly",
        ).pack(fill=tk.X, pady=(6, 14))
        ttk.Button(
            create_card,
            text="Buat Pengguna",
            command=self.create_user,
            style="Primary.TButton",
        ).pack(fill=tk.X)

        role_card = ttk.Frame(form_panel, padding=16, style="Card.TFrame")
        role_card.pack(fill=tk.X, pady=(14, 0))
        ttk.Label(
            role_card,
            text="Pelantikan Role",
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor=tk.W, pady=(0, 14))
        ttk.Label(
            role_card,
            text="Pilih pengguna dari tabel, lalu tetapkan role barunya.",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
            wraplength=340,
        ).pack(anchor=tk.W, pady=(0, 10))
        ttk.Combobox(
            role_card,
            textvariable=self.selected_role_var,
            values=list(ROLE_LABELS.keys()),
            state="readonly",
        ).pack(fill=tk.X, pady=(0, 14))
        ttk.Button(
            role_card,
            text="Simpan Role",
            command=self.update_selected_user_role,
            style="Primary.TButton",
        ).pack(fill=tk.X)

        self.load_users()

    def build_advisor_tab(self, parent):
        paned = ttk.PanedWindow(parent, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)

        table_panel = ttk.Frame(paned, padding=(0, 0, 12, 0))
        form_panel = ttk.Frame(paned, padding=(12, 0, 0, 0))
        paned.add(table_panel, weight=3)
        paned.add(form_panel, weight=2)

        ttk.Label(
            table_panel,
            text="Mahasiswa dan Dosen Pembimbing",
            style="Section.TLabel",
        ).pack(anchor=tk.W, pady=(0, 8))

        columns = ("nama", "username", "pembimbing")
        self.mahasiswa_table = ttk.Treeview(
            table_panel,
            columns=columns,
            show="headings",
        )
        self.mahasiswa_table.heading("nama", text="Mahasiswa")
        self.mahasiswa_table.heading("username", text="Username")
        self.mahasiswa_table.heading("pembimbing", text="Dosen Pembimbing")
        self.mahasiswa_table.column("nama", width=220)
        self.mahasiswa_table.column("username", width=150)
        self.mahasiswa_table.column("pembimbing", width=230)
        self.mahasiswa_table.pack(fill=tk.BOTH, expand=True)
        self.mahasiswa_table.bind("<ButtonRelease-1>", self.on_mahasiswa_selected)

        form = ttk.Frame(form_panel, padding=16, style="Card.TFrame")
        form.pack(fill=tk.X)
        ttk.Label(
            form,
            text="Tetapkan Pembimbing",
            style="Surface.TLabel",
            font=("Segoe UI", 12, "bold"),
        ).pack(anchor=tk.W, pady=(0, 14))
        ttk.Label(
            form,
            text="Setiap mahasiswa sebaiknya memiliki satu dosen pembimbing aktif.",
            style="Surface.TLabel",
            foreground=COLORS["muted"],
            wraplength=340,
        ).pack(anchor=tk.W, pady=(0, 10))

        ttk.Label(form, text="Dosen Pembimbing", style="Surface.TLabel").pack(anchor=tk.W)
        self.advisor_combo = ttk.Combobox(
            form,
            textvariable=self.advisor_var,
            state="readonly",
        )
        self.advisor_combo.pack(fill=tk.X, pady=(6, 14))
        ttk.Button(
            form,
            text="Simpan Pembimbing",
            command=self.assign_advisor,
            style="Primary.TButton",
        ).pack(fill=tk.X)

        self.load_advisor_options()
        self.load_mahasiswa()

    def add_labeled_entry(self, parent, label, variable, show=None):
        ttk.Label(parent, text=label, style="Surface.TLabel").pack(anchor=tk.W)
        ttk.Entry(parent, textvariable=variable, show=show).pack(
            fill=tk.X,
            pady=(6, 14),
        )

    def option_label(self, user):
        return f"{user['id']} - {user['nama']}"

    def load_course_options(self):
        self.lecturer_options = {
            self.option_label(user): user
            for user in User.get_users_by_role("dosen")
        }
        self.lecturer_combo.configure(values=list(self.lecturer_options.keys()))
        if self.lecturer_options and not self.course_lecturer_var.get():
            self.course_lecturer_var.set(next(iter(self.lecturer_options)))

    def load_advisor_options(self):
        self.advisor_options = {
            self.option_label(user): user
            for user in User.get_users_by_role("dosen")
        }
        self.advisor_combo.configure(values=list(self.advisor_options.keys()))
        if self.advisor_options and not self.advisor_var.get():
            self.advisor_var.set(next(iter(self.advisor_options)))

    def load_courses(self):
        self.course_by_item = {}
        for item_id in self.course_table.get_children():
            self.course_table.delete(item_id)

        for course in User.get_admin_courses():
            item_id = self.course_table.insert(
                "",
                tk.END,
                values=(
                    course["kode"],
                    course["nama"],
                    course["dosen_pengampu"],
                    course["jumlah_mahasiswa"],
                ),
            )
            self.course_by_item[item_id] = course

    def on_course_selected(self, _event=None):
        selected = self.course_table.selection()
        if not selected:
            return

        course = self.course_by_item[selected[0]]
        self.selected_course_id = course["id"]
        self.course_code_var.set(course["kode"])
        self.course_name_var.set(course["nama"])
        for label, user in self.lecturer_options.items():
            if user["id"] == course["dosen_id"]:
                self.course_lecturer_var.set(label)
                break

    def clear_course_form(self):
        self.selected_course_id = None
        self.course_code_var.set("")
        self.course_name_var.set("")
        if self.lecturer_options:
            self.course_lecturer_var.set(next(iter(self.lecturer_options)))

    def save_course(self):
        lecturer = self.lecturer_options.get(self.course_lecturer_var.get())
        if not lecturer:
            messagebox.showerror("Dosen Kosong", "Pilih dosen pengampu terlebih dahulu.")
            return

        try:
            User.save_admin_course(
                self.selected_course_id,
                self.course_code_var.get(),
                self.course_name_var.get(),
                lecturer["id"],
            )
        except ValueError as error:
            messagebox.showerror("Gagal Menyimpan", str(error))
            return

        messagebox.showinfo("Berhasil", "Matakuliah berhasil disimpan.")
        self.clear_course_form()
        self.load_courses()

    def load_users(self):
        self.user_by_item = {}
        for item_id in self.user_table.get_children():
            self.user_table.delete(item_id)

        for user in User.get_all_users():
            item_id = self.user_table.insert(
                "",
                tk.END,
                values=(
                    user["nama"],
                    user["username"],
                    user["email"] or "-",
                    ROLE_LABELS.get(user["role"], user["role"]),
                ),
            )
            self.user_by_item[item_id] = user

    def on_user_selected(self, _event=None):
        selected = self.user_table.selection()
        if not selected:
            return

        user = self.user_by_item[selected[0]]
        self.selected_user_id = user["id"]
        self.selected_role_var.set(user["role"])

    def create_user(self):
        try:
            User.create_user(
                self.username_var.get(),
                self.email_var.get(),
                self.password_var.get(),
                self.user_name_var.get(),
                self.role_var.get(),
            )
        except ValueError as error:
            messagebox.showerror("Gagal Membuat", str(error))
            return

        messagebox.showinfo("Berhasil", "Pengguna berhasil dibuat.")
        self.user_name_var.set("")
        self.username_var.set("")
        self.email_var.set("")
        self.password_var.set("")
        self.refresh_all()

    def update_selected_user_role(self):
        if not self.selected_user_id:
            messagebox.showwarning("Pilih Pengguna", "Pilih pengguna terlebih dahulu.")
            return

        try:
            User.update_user_role(self.selected_user_id, self.selected_role_var.get())
        except ValueError as error:
            messagebox.showerror("Gagal Menyimpan", str(error))
            return

        messagebox.showinfo("Berhasil", "Role pengguna berhasil disimpan.")
        self.refresh_all()

    def load_mahasiswa(self):
        self.mahasiswa_by_item = {}
        for item_id in self.mahasiswa_table.get_children():
            self.mahasiswa_table.delete(item_id)

        for mahasiswa in User.get_all_mahasiswa():
            item_id = self.mahasiswa_table.insert(
                "",
                tk.END,
                values=(
                    mahasiswa["nama"],
                    mahasiswa["username"],
                    mahasiswa["dosen_pembimbing"] or "Belum ditetapkan",
                ),
            )
            self.mahasiswa_by_item[item_id] = mahasiswa

    def on_mahasiswa_selected(self, _event=None):
        selected = self.mahasiswa_table.selection()
        if not selected:
            return

        mahasiswa = self.mahasiswa_by_item[selected[0]]
        for label, user in self.advisor_options.items():
            if user["id"] == mahasiswa["dosen_pembimbing_id"]:
                self.advisor_var.set(label)
                break

    def assign_advisor(self):
        selected = self.mahasiswa_table.selection()
        if not selected:
            messagebox.showwarning("Pilih Mahasiswa", "Pilih mahasiswa terlebih dahulu.")
            return

        advisor = self.advisor_options.get(self.advisor_var.get())
        if not advisor:
            messagebox.showerror(
                "Pembimbing Kosong",
                "Pilih dosen pembimbing terlebih dahulu.",
            )
            return

        mahasiswa = self.mahasiswa_by_item[selected[0]]
        try:
            User.assign_dosen_pembimbing(mahasiswa["id"], advisor["id"])
        except ValueError as error:
            messagebox.showerror("Gagal Menyimpan", str(error))
            return

        messagebox.showinfo("Berhasil", "Dosen pembimbing berhasil ditetapkan.")
        self.load_mahasiswa()

    def refresh_all(self):
        self.load_course_options()
        self.load_advisor_options()
        self.load_courses()
        self.load_users()
        self.load_mahasiswa()
