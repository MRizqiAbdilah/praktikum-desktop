import sqlite3

DB_NAME = "absensi.db"

def get_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize database with tables"""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("PRAGMA foreign_keys = OFF")

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
                CHECK (name IN ('admin', 'dosen', 'mahasiswa'))
        )
    ''')
    ensure_current_role_support(cursor)

    cursor.executemany('''
        INSERT OR IGNORE INTO roles (name)
        VALUES (?)
    ''', [
        ("admin",),
        ("dosen",),
        ("mahasiswa",),
    ])
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            nama TEXT NOT NULL,
            dosen_pembimbing_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (role_id) REFERENCES roles(id),
            FOREIGN KEY (dosen_pembimbing_id) REFERENCES users(id)
        )
    ''')

    cursor.execute("PRAGMA table_info(users)")
    user_columns = [column["name"] for column in cursor.fetchall()]
    if "role" in user_columns or "role_id" not in user_columns:
        migrate_users_to_role_id(cursor, user_columns)
    elif "email" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")

    cursor.execute("PRAGMA table_info(users)")
    user_columns = [column["name"] for column in cursor.fetchall()]
    if "dosen_pembimbing_id" not in user_columns:
        cursor.execute("ALTER TABLE users ADD COLUMN dosen_pembimbing_id INTEGER")

    cursor.execute('''
        CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email
        ON users(email)
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matakuliah (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode TEXT UNIQUE NOT NULL,
            nama TEXT NOT NULL,
            dosen_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (dosen_id) REFERENCES users(id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS matakuliah_mahasiswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matakuliah_id INTEGER NOT NULL,
            mahasiswa_id INTEGER NOT NULL,
            FOREIGN KEY (matakuliah_id) REFERENCES matakuliah(id),
            FOREIGN KEY (mahasiswa_id) REFERENCES users(id),
            UNIQUE(matakuliah_id, mahasiswa_id)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pertemuan_materi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            matakuliah_id INTEGER NOT NULL,
            pertemuan INTEGER NOT NULL CHECK (pertemuan BETWEEN 1 AND 16),
            materi TEXT NOT NULL,
            deskripsi TEXT,
            file_pendukung TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (matakuliah_id) REFERENCES matakuliah(id),
            UNIQUE(matakuliah_id, pertemuan)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS krs_pengajuan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mahasiswa_id INTEGER NOT NULL,
            matakuliah_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected')),
            catatan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (mahasiswa_id) REFERENCES users(id),
            FOREIGN KEY (matakuliah_id) REFERENCES matakuliah(id),
            UNIQUE(mahasiswa_id, matakuliah_id)
        )
    ''')
    
    # Create Absensi table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS absensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            matakuliah_id INTEGER,
            pertemuan INTEGER DEFAULT 1,
            tanggal DATE NOT NULL,
            jam_masuk TIME,
            jam_pulang TIME,
            status TEXT DEFAULT 'hadir',
            keterangan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (matakuliah_id) REFERENCES matakuliah(id),
            UNIQUE(user_id, matakuliah_id, pertemuan)
        )
    ''')

    cursor.execute("PRAGMA table_info(absensi)")
    absensi_columns = [column["name"] for column in cursor.fetchall()]
    if "matakuliah_id" not in absensi_columns:
        cursor.execute("ALTER TABLE absensi ADD COLUMN matakuliah_id INTEGER")
    if "pertemuan" not in absensi_columns:
        cursor.execute("ALTER TABLE absensi ADD COLUMN pertemuan INTEGER DEFAULT 1")
    if not has_absensi_unique_target(cursor):
        migrate_absensi_unique_target(cursor)
    
    conn.commit()
    cursor.execute("PRAGMA foreign_keys = ON")
    conn.close()

def migrate_users_to_role_id(cursor, user_columns):
    """Migrate old users.role text column into users.role_id foreign key."""
    cursor.execute("ALTER TABLE users RENAME TO users_old")
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            password TEXT NOT NULL,
            role_id INTEGER NOT NULL,
            nama TEXT NOT NULL,
            dosen_pembimbing_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (role_id) REFERENCES roles(id),
            FOREIGN KEY (dosen_pembimbing_id) REFERENCES users(id)
        )
    ''')

    email_expression = "u.email" if "email" in user_columns else "NULL"
    role_expression = "u.role" if "role" in user_columns else "'mahasiswa'"
    created_expression = (
        "u.created_at" if "created_at" in user_columns else "CURRENT_TIMESTAMP"
    )
    pembimbing_expression = (
        "u.dosen_pembimbing_id" if "dosen_pembimbing_id" in user_columns else "NULL"
    )
    cursor.execute(f'''
        INSERT INTO users
            (id, username, email, password, role_id, nama, dosen_pembimbing_id, created_at)
        SELECT
            u.id,
            u.username,
            {email_expression},
            u.password,
            r.id,
            u.nama,
            {pembimbing_expression},
            {created_expression}
        FROM users_old u
        JOIN roles r ON r.name = {role_expression}
    ''')
    cursor.execute("DROP TABLE users_old")

def ensure_current_role_support(cursor):
    """Rebuild old roles table and merge dosen pembimbing into dosen."""
    cursor.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE type = 'table' AND name = 'roles'
    """)
    table = cursor.fetchone()
    if table and "'admin'" in table["sql"] and "'dosen pembimbing'" not in table["sql"]:
        return

    cursor.execute("SELECT id FROM roles WHERE name = 'dosen'")
    dosen = cursor.fetchone()
    cursor.execute("SELECT id FROM roles WHERE name = 'dosen pembimbing'")
    old_pembimbing = cursor.fetchone()
    if dosen and old_pembimbing:
        cursor.execute(
            "UPDATE users SET role_id = ? WHERE role_id = ?",
            (dosen["id"], old_pembimbing["id"]),
        )

    cursor.execute("ALTER TABLE roles RENAME TO roles_old")
    cursor.execute('''
        CREATE TABLE roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
                CHECK (name IN ('admin', 'dosen', 'mahasiswa'))
        )
    ''')
    cursor.execute('''
        INSERT INTO roles (id, name)
        SELECT id, name
        FROM roles_old
        WHERE name IN ('admin', 'dosen', 'mahasiswa')
    ''')
    cursor.execute("DROP TABLE roles_old")

def has_absensi_unique_target(cursor):
    """Check whether absensi has the required unique key."""
    cursor.execute("PRAGMA index_list(absensi)")
    indexes = cursor.fetchall()
    for index in indexes:
        if not index["unique"]:
            continue
        cursor.execute(f"PRAGMA index_info({index['name']})")
        columns = [row["name"] for row in cursor.fetchall()]
        if columns == ["user_id", "matakuliah_id", "pertemuan"]:
            return True
    return False

def migrate_absensi_unique_target(cursor):
    """Rebuild absensi table with unique user-course-meeting key."""
    cursor.execute("ALTER TABLE absensi RENAME TO absensi_old")
    cursor.execute('''
        CREATE TABLE absensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            matakuliah_id INTEGER,
            pertemuan INTEGER DEFAULT 1,
            tanggal DATE NOT NULL,
            jam_masuk TIME,
            jam_pulang TIME,
            status TEXT DEFAULT 'hadir',
            keterangan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (matakuliah_id) REFERENCES matakuliah(id),
            UNIQUE(user_id, matakuliah_id, pertemuan)
        )
    ''')

    cursor.execute("PRAGMA table_info(absensi_old)")
    old_columns = [column["name"] for column in cursor.fetchall()]
    matakuliah_expression = (
        "matakuliah_id" if "matakuliah_id" in old_columns else "NULL"
    )
    pertemuan_expression = "pertemuan" if "pertemuan" in old_columns else "1"
    jam_masuk_expression = "jam_masuk" if "jam_masuk" in old_columns else "NULL"
    jam_pulang_expression = "jam_pulang" if "jam_pulang" in old_columns else "NULL"
    keterangan_expression = "keterangan" if "keterangan" in old_columns else "NULL"
    created_expression = (
        "created_at" if "created_at" in old_columns else "CURRENT_TIMESTAMP"
    )

    cursor.execute(f'''
        INSERT OR IGNORE INTO absensi
            (id, user_id, matakuliah_id, pertemuan, tanggal, jam_masuk,
             jam_pulang, status, keterangan, created_at)
        SELECT
            id,
            user_id,
            {matakuliah_expression},
            {pertemuan_expression},
            tanggal,
            {jam_masuk_expression},
            {jam_pulang_expression},
            status,
            {keterangan_expression},
            {created_expression}
        FROM absensi_old
    ''')
    cursor.execute("DROP TABLE absensi_old")

def insert_default_data():
    """Insert default users"""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, name FROM roles")
        role_ids = {row["name"]: row["id"] for row in cursor.fetchall()}
        default_users = [
            ("admin", "admin@example.com", "123456", role_ids["admin"], "Administrator"),
            ("dosen1", "dosen1@example.com", "123456", role_ids["dosen"], "Dr. Saeful"),
            ("pembimbing1", "pembimbing1@example.com", "123456", role_ids["dosen"], "Dr. Ratna Pembimbing"),
            ("mahasiswa1", "mahasiswa1@example.com", "123456", role_ids["mahasiswa"], "Andi Pratama"),
            ("mahasiswa2", "mahasiswa2@example.com", "123456", role_ids["mahasiswa"], "Siti Nurhaliza"),
            ("mahasiswa3", "mahasiswa3@example.com", "123456", role_ids["mahasiswa"], "Budi Santoso"),
        ]

        cursor.executemany('''
            INSERT OR IGNORE INTO users (username, email, password, role_id, nama)
            VALUES (?, ?, ?, ?, ?)
        ''', default_users)

        seed_academic_data(cursor)
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    finally:
        conn.close()

def seed_academic_data(cursor):
    """Insert sample course and attendance data."""
    cursor.execute("SELECT id FROM users WHERE username = ?", ("dosen1",))
    dosen = cursor.fetchone()
    cursor.execute("SELECT id FROM users WHERE username = ?", ("pembimbing1",))
    pembimbing = cursor.fetchone()
    if not dosen or not pembimbing:
        return

    courses = [
        ("IF101", "Pemrograman Dasar", dosen["id"]),
        ("IF202", "Basis Data", dosen["id"]),
        ("IF303", "Rekayasa Perangkat Lunak", dosen["id"]),
    ]
    cursor.executemany('''
        INSERT OR IGNORE INTO matakuliah (kode, nama, dosen_id)
        VALUES (?, ?, ?)
    ''', courses)

    cursor.execute('''
        SELECT u.id
        FROM users u
        JOIN roles r ON r.id = u.role_id
        WHERE r.name = 'mahasiswa'
        ORDER BY u.nama
    ''')
    mahasiswa_ids = [row["id"] for row in cursor.fetchall()]
    cursor.execute('''
        UPDATE users
        SET dosen_pembimbing_id = ?
        WHERE id IN (
            SELECT u.id
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE r.name = 'mahasiswa'
        )
        AND dosen_pembimbing_id IS NULL
    ''', (pembimbing["id"],))
    cursor.execute('SELECT id FROM matakuliah ORDER BY id')
    course_ids = [row["id"] for row in cursor.fetchall()]

    if len(mahasiswa_ids) < 2 or len(course_ids) < 2:
        return

    for course_id in course_ids:
        seed_course_meetings(cursor, course_id)

    enrolled_pairs = [
        (course_ids[0], mahasiswa_ids[0]),
        (course_ids[0], mahasiswa_ids[1]),
        (course_ids[1], mahasiswa_ids[1]),
    ]
    for course_id, mahasiswa_id in enrolled_pairs:
        cursor.execute('''
            INSERT OR IGNORE INTO matakuliah_mahasiswa (matakuliah_id, mahasiswa_id)
            VALUES (?, ?)
        ''', (course_id, mahasiswa_id))
        cursor.execute('''
            INSERT OR IGNORE INTO krs_pengajuan
                (mahasiswa_id, matakuliah_id, status, catatan)
            VALUES (?, ?, 'approved', 'Data awal disetujui')
        ''', (mahasiswa_id, course_id))

    sample_absensi = [
        (mahasiswa_ids[0], course_ids[0], 1, "2026-06-01", "hadir", "Hadir"),
        (mahasiswa_ids[0], course_ids[0], 2, "2026-06-08", "izin/sakit", "Izin keluarga"),
        (mahasiswa_ids[1], course_ids[0], 1, "2026-06-01", "alpha", "Tidak hadir"),
        (mahasiswa_ids[1], course_ids[1], 1, "2026-06-03", "hadir", "Hadir"),
    ]

    for user_id, course_id, pertemuan, tanggal, status, keterangan in sample_absensi:
        cursor.execute('''
            INSERT OR IGNORE INTO absensi
                (user_id, matakuliah_id, pertemuan, tanggal, status, keterangan)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, course_id, pertemuan, tanggal, status, keterangan))

def seed_course_meetings(cursor, course_id):
    """Insert the default 16 meetings for one course."""
    default_meetings = [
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
    for pertemuan, materi, deskripsi in default_meetings:
        cursor.execute('''
            INSERT OR IGNORE INTO pertemuan_materi
                (matakuliah_id, pertemuan, materi, deskripsi, file_pendukung)
            VALUES (?, ?, ?, ?, '')
        ''', (course_id, pertemuan, materi, deskripsi))

if __name__ == "__main__":
    init_database()
    insert_default_data()
    print("Database initialized successfully!")
