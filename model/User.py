import sqlite3
from database import get_connection, seed_course_meetings

class User:
    """Model untuk User"""
    
    @staticmethod
    def login(identifier, password):
        """Login pengguna memakai username atau email."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, r.name AS role
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE (u.username = ? OR u.email = ?) AND u.password = ?
        ''', (identifier, identifier, password))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None

    @staticmethod
    def register(username, email, password, role="mahasiswa"):
        """Register pengguna baru."""
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute('SELECT id FROM roles WHERE name = ?', (role,))
            role_row = cursor.fetchone()
            if not role_row:
                raise ValueError("Role tidak valid.")

            cursor.execute('''
                INSERT INTO users (username, email, password, role_id, nama)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password, role_row["id"], username))
            conn.commit()
            return User.login(username, password)
        except sqlite3.IntegrityError as error:
            message = str(error).lower()
            if "users.email" in message:
                raise ValueError("Email sudah terdaftar. Gunakan email lain.") from error
            if "users.username" in message:
                raise ValueError("Username sudah digunakan. Pilih username lain.") from error
            raise ValueError("Registrasi gagal. Periksa kembali data yang dimasukkan.") from error
        finally:
            conn.close()
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, r.name AS role
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE u.id = ?
        ''', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def get_all_mahasiswa():
        """Get all mahasiswa"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, r.name AS role, p.nama AS dosen_pembimbing
            FROM users u
            JOIN roles r ON r.id = u.role_id
            LEFT JOIN users p ON p.id = u.dosen_pembimbing_id
            WHERE r.name = 'mahasiswa'
            ORDER BY u.nama
        ''')
        users = cursor.fetchall()
        conn.close()
        return [dict(user) for user in users]
    
    @staticmethod
    def get_all_users():
        """Get all users"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, r.name AS role
            FROM users u
            JOIN roles r ON r.id = u.role_id
            ORDER BY u.nama
        ''')
        users = cursor.fetchall()
        conn.close()
        return [dict(user) for user in users]

    @staticmethod
    def get_roles():
        """Get all roles."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM roles ORDER BY name")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_users_by_role(role):
        """Get users for one role."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.*, r.name AS role
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE r.name = ?
            ORDER BY u.nama
        ''', (role,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def create_user(username, email, password, nama, role):
        """Create a user managed by admin."""
        username = username.strip()
        email = email.strip().lower()
        nama = nama.strip()

        if not username or not email or not password or not nama:
            raise ValueError("Nama, username, email, dan password wajib diisi.")
        if len(password) < 6:
            raise ValueError("Password minimal 6 karakter.")

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id FROM roles WHERE name = ?", (role,))
            role_row = cursor.fetchone()
            if not role_row:
                raise ValueError("Role tidak valid.")

            cursor.execute('''
                INSERT INTO users (username, email, password, role_id, nama)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, email, password, role_row["id"], nama))
            conn.commit()
        except sqlite3.IntegrityError as error:
            message = str(error).lower()
            if "users.email" in message:
                raise ValueError("Email sudah terdaftar.") from error
            if "users.username" in message:
                raise ValueError("Username sudah digunakan.") from error
            raise ValueError("Pengguna gagal dibuat.") from error
        finally:
            conn.close()

    @staticmethod
    def update_user_role(user_id, role):
        """Promote or change one user's role."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id FROM roles WHERE name = ?", (role,))
            role_row = cursor.fetchone()
            if not role_row:
                raise ValueError("Role tidak valid.")

            cursor.execute("SELECT name FROM roles WHERE id = (SELECT role_id FROM users WHERE id = ?)", (user_id,))
            current_role = cursor.fetchone()
            if current_role and current_role["name"] == "admin" and role != "admin":
                raise ValueError("Role admin utama tidak boleh diturunkan.")

            if role == "mahasiswa":
                cursor.execute('''
                    UPDATE users
                    SET role_id = ?
                    WHERE id = ?
                ''', (role_row["id"], user_id))
            else:
                cursor.execute('''
                    UPDATE users
                    SET role_id = ?, dosen_pembimbing_id = NULL
                    WHERE id = ?
                ''', (role_row["id"], user_id))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def assign_dosen_pembimbing(mahasiswa_id, dosen_pembimbing_id):
        """Assign an academic advisor to one student."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT u.id
                FROM users u
                JOIN roles r ON r.id = u.role_id
                WHERE u.id = ? AND r.name = 'mahasiswa'
            ''', (mahasiswa_id,))
            if not cursor.fetchone():
                raise ValueError("Mahasiswa tidak ditemukan.")

            cursor.execute('''
                SELECT u.id
                FROM users u
                JOIN roles r ON r.id = u.role_id
                WHERE u.id = ? AND r.name = 'dosen'
            ''', (dosen_pembimbing_id,))
            if not cursor.fetchone():
                raise ValueError("Dosen pembimbing harus memiliki role dosen.")

            cursor.execute('''
                UPDATE users
                SET dosen_pembimbing_id = ?
                WHERE id = ?
            ''', (dosen_pembimbing_id, mahasiswa_id))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_admin_courses():
        """Get all courses for admin management."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                m.id,
                m.kode,
                m.nama,
                m.dosen_id,
                d.nama AS dosen_pengampu,
                COUNT(mm.mahasiswa_id) AS jumlah_mahasiswa
            FROM matakuliah m
            JOIN users d ON d.id = m.dosen_id
            LEFT JOIN matakuliah_mahasiswa mm ON mm.matakuliah_id = m.id
            GROUP BY m.id, m.kode, m.nama, m.dosen_id, d.nama
            ORDER BY m.kode ASC
        ''')
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def save_admin_course(course_id, kode, nama, dosen_id):
        """Create or update a course and its lecturer."""
        kode = kode.strip().upper()
        nama = nama.strip()
        if not kode or not nama:
            raise ValueError("Kode dan nama matakuliah wajib diisi.")

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT u.id
                FROM users u
                JOIN roles r ON r.id = u.role_id
                WHERE u.id = ? AND r.name = 'dosen'
            ''', (dosen_id,))
            if not cursor.fetchone():
                raise ValueError("Dosen pengampu tidak valid.")

            if course_id:
                cursor.execute('''
                    UPDATE matakuliah
                    SET kode = ?, nama = ?, dosen_id = ?
                    WHERE id = ?
                ''', (kode, nama, dosen_id, course_id))
                saved_course_id = course_id
            else:
                cursor.execute('''
                    INSERT INTO matakuliah (kode, nama, dosen_id)
                    VALUES (?, ?, ?)
                ''', (kode, nama, dosen_id))
                saved_course_id = cursor.lastrowid

            seed_course_meetings(cursor, saved_course_id)
            conn.commit()
        except sqlite3.IntegrityError as error:
            message = str(error).lower()
            if "matakuliah.kode" in message:
                raise ValueError("Kode matakuliah sudah digunakan.") from error
            raise ValueError("Matakuliah gagal disimpan.") from error
        finally:
            conn.close()

    @staticmethod
    def get_mahasiswa_summary(user_id):
        """Get attendance score cards for one student."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                SUM(CASE WHEN status = 'hadir' THEN 1 ELSE 0 END) AS hadir,
                SUM(CASE WHEN status = 'alpha' THEN 1 ELSE 0 END) AS alpha,
                SUM(CASE WHEN status = 'izin/sakit' THEN 1 ELSE 0 END) AS izin_sakit
            FROM absensi
            WHERE user_id = ?
        ''', (user_id,))
        summary = cursor.fetchone()
        conn.close()
        return {
            "hadir": summary["hadir"] or 0,
            "alpha": summary["alpha"] or 0,
            "izin_sakit": summary["izin_sakit"] or 0,
        }

    @staticmethod
    def get_mahasiswa_riwayat(user_id):
        """Get attendance history for one student."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                a.tanggal,
                m.nama AS matakuliah,
                d.nama AS dosen_pengampu,
                a.status,
                a.keterangan
            FROM absensi a
            LEFT JOIN matakuliah m ON m.id = a.matakuliah_id
            LEFT JOIN users d ON d.id = m.dosen_id
            WHERE a.user_id = ?
            ORDER BY a.tanggal DESC, m.nama ASC
        ''', (user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_courses_by_dosen(dosen_id):
        """Get courses handled by one lecturer."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                m.id,
                m.kode,
                m.nama,
                COUNT(mm.mahasiswa_id) AS jumlah_mahasiswa
            FROM matakuliah m
            LEFT JOIN matakuliah_mahasiswa mm ON mm.matakuliah_id = m.id
            WHERE m.dosen_id = ?
            GROUP BY m.id, m.kode, m.nama
            ORDER BY m.nama ASC
        ''', (dosen_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_course_students(matakuliah_id):
        """Get students enrolled in a course."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT u.id, u.nama, u.username, u.email
            FROM matakuliah_mahasiswa mm
            JOIN users u ON u.id = mm.mahasiswa_id
            WHERE mm.matakuliah_id = ?
            ORDER BY u.nama ASC
        ''', (matakuliah_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_available_courses_for_mahasiswa(mahasiswa_id):
        """Get all courses with KRS status for one student."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                m.id,
                m.kode,
                m.nama,
                d.nama AS dosen_pengampu,
                COALESCE(k.status, 'belum diajukan') AS status
            FROM matakuliah m
            JOIN users d ON d.id = m.dosen_id
            LEFT JOIN krs_pengajuan k
                ON k.matakuliah_id = m.id AND k.mahasiswa_id = ?
            ORDER BY m.nama ASC
        ''', (mahasiswa_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_enrolled_courses_for_mahasiswa(mahasiswa_id):
        """Get approved courses taken by one student."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                m.id,
                m.kode,
                m.nama,
                d.nama AS dosen_pengampu
            FROM matakuliah_mahasiswa mm
            JOIN matakuliah m ON m.id = mm.matakuliah_id
            JOIN users d ON d.id = m.dosen_id
            WHERE mm.mahasiswa_id = ?
            ORDER BY m.nama ASC
        ''', (mahasiswa_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def request_krs(mahasiswa_id, matakuliah_id):
        """Submit a KRS request for approval."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT dosen_pembimbing_id
                FROM users
                WHERE id = ?
            ''', (mahasiswa_id,))
            mahasiswa = cursor.fetchone()
            if not mahasiswa or not mahasiswa["dosen_pembimbing_id"]:
                raise ValueError(
                    "Mahasiswa belum memiliki dosen pembimbing. Hubungi admin."
                )

            cursor.execute('''
                INSERT INTO krs_pengajuan (mahasiswa_id, matakuliah_id, status)
                VALUES (?, ?, 'pending')
                ON CONFLICT(mahasiswa_id, matakuliah_id)
                DO UPDATE SET
                    status = CASE
                        WHEN status = 'rejected' THEN 'pending'
                        ELSE status
                    END,
                    catatan = CASE
                        WHEN status = 'rejected' THEN NULL
                        ELSE catatan
                    END,
                    updated_at = CURRENT_TIMESTAMP
            ''', (mahasiswa_id, matakuliah_id))
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_krs_requests(status="pending", dosen_pembimbing_id=None):
        """Get KRS requests for academic advisor approval."""
        conn = get_connection()
        cursor = conn.cursor()
        params = [status]
        advisor_filter = ""
        if dosen_pembimbing_id is not None:
            advisor_filter = "AND u.dosen_pembimbing_id = ?"
            params.append(dosen_pembimbing_id)

        cursor.execute(f'''
            SELECT
                k.id,
                k.status,
                k.catatan,
                k.created_at,
                u.nama AS mahasiswa,
                u.username,
                m.kode,
                m.nama AS matakuliah,
                d.nama AS dosen_pengampu
            FROM krs_pengajuan k
            JOIN users u ON u.id = k.mahasiswa_id
            JOIN matakuliah m ON m.id = k.matakuliah_id
            JOIN users d ON d.id = m.dosen_id
            WHERE k.status = ?
            {advisor_filter}
            ORDER BY k.created_at ASC
        ''', params)
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def decide_krs(request_id, decision, catatan=""):
        """Approve or reject one KRS request."""
        if decision not in {"approved", "rejected"}:
            raise ValueError("Keputusan KRS tidak valid.")

        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                SELECT mahasiswa_id, matakuliah_id
                FROM krs_pengajuan
                WHERE id = ?
            ''', (request_id,))
            request = cursor.fetchone()
            if not request:
                raise ValueError("Pengajuan KRS tidak ditemukan.")

            cursor.execute('''
                UPDATE krs_pengajuan
                SET status = ?, catatan = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (decision, catatan, request_id))

            if decision == "approved":
                cursor.execute('''
                    INSERT OR IGNORE INTO matakuliah_mahasiswa
                        (matakuliah_id, mahasiswa_id)
                    VALUES (?, ?)
                ''', (request["matakuliah_id"], request["mahasiswa_id"]))

            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def get_attendance_for_meeting(matakuliah_id, pertemuan):
        """Get saved attendance for a course meeting."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_id, status
            FROM absensi
            WHERE matakuliah_id = ? AND pertemuan = ?
        ''', (matakuliah_id, pertemuan))
        rows = cursor.fetchall()
        conn.close()
        return {row["user_id"]: row["status"] for row in rows}

    @staticmethod
    def get_course_meetings(matakuliah_id):
        """Get the 16 editable course meetings."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, matakuliah_id, pertemuan, materi, deskripsi, file_pendukung
            FROM pertemuan_materi
            WHERE matakuliah_id = ?
            ORDER BY pertemuan ASC
        ''', (matakuliah_id,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def save_course_meeting(matakuliah_id, pertemuan, materi, deskripsi, file_pendukung):
        """Update editable meeting material information."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO pertemuan_materi
                (matakuliah_id, pertemuan, materi, deskripsi, file_pendukung)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(matakuliah_id, pertemuan)
            DO UPDATE SET
                materi = excluded.materi,
                deskripsi = excluded.deskripsi,
                file_pendukung = excluded.file_pendukung,
                updated_at = CURRENT_TIMESTAMP
        ''', (matakuliah_id, pertemuan, materi, deskripsi, file_pendukung))
        conn.commit()
        conn.close()

    @staticmethod
    def get_course_by_id(matakuliah_id):
        """Get one course."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM matakuliah WHERE id = ?', (matakuliah_id,))
        course = cursor.fetchone()
        conn.close()
        return dict(course) if course else None

    @staticmethod
    def save_attendance(matakuliah_id, pertemuan, tanggal, attendance_map):
        """Save attendance for all selected students."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            for mahasiswa_id, status in attendance_map.items():
                keterangan = status.replace("/", " / ").title()
                cursor.execute('''
                    SELECT id
                    FROM absensi
                    WHERE user_id = ? AND matakuliah_id = ? AND pertemuan = ?
                ''', (mahasiswa_id, matakuliah_id, pertemuan))
                existing = cursor.fetchone()

                if existing:
                    cursor.execute('''
                        UPDATE absensi
                        SET tanggal = ?, status = ?, keterangan = ?
                        WHERE id = ?
                    ''', (tanggal, status, keterangan, existing["id"]))
                else:
                    cursor.execute('''
                        INSERT INTO absensi
                            (user_id, matakuliah_id, pertemuan, tanggal, status, keterangan)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (
                        mahasiswa_id,
                        matakuliah_id,
                        pertemuan,
                        tanggal,
                        status,
                        keterangan,
                    ))
            conn.commit()
        finally:
            conn.close()
