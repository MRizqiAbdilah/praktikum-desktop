
# Aplikasi Absensi (Desktop)

Repositori ini berisi aplikasi desktop sederhana untuk sistem absensi kampus.

**Fitur:**
- **Login**: Antarmuka login untuk admin, dosen, dan mahasiswa.
- **Mode Dosen & Pembimbing**: Tampilan khusus untuk dosen pengampu dan dosen pembimbing.
- **Manajemen Mata Kuliah & KRS**: Tampilan untuk melihat dan mengelola mata kuliah serta KRS mahasiswa.

**Persyaratan**
- Python 3.10 atau lebih baru
- Dependensi dikelola melalui `pyproject.toml`

**Instalasi (singkat)**
1. Buat virtual environment dan aktifkan.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt  # atau gunakan pyproject/pip-tools sesuai preferensi
```

**Menjalankan aplikasi**

Jalankan file utama:

```bash
python main.py
```

Jika aplikasi menggunakan GUI berbasis library (mis. Tkinter, PyQt), pastikan dependensi terkait terpasang.

**Struktur proyek (ringkas)**

- `main.py` — Entrypoint aplikasi
- `database.py` — Modul koneksi/konfigurasi database
- `conntroller/` — Logika kontrol aplikasi
- `model/` — Model data (mis. `User.py`)
- `views/` — Semua view/UI (mis. `view_login.py`, `view_admin_dashboard.py`)
- `images/` — Aset gambar digunakan oleh README dan UI


**Gambar / Contoh antarmuka**

Berikut screenshot/aset yang ada di folder `images`, beserta penjelasan singkat masing-masing:

![admin-matakuliah](images/admin-matakuliah.png)

Keterangan: Dashboard admin untuk mengelola mata kuliah — menambah, mengedit, dan menghapus mata kuliah.

![admin-pembimbing](images/admin-pembimbing.png)

Keterangan: Antarmuka admin untuk menetapkan dosen pembimbing dan manajemen pembimbingan.

![dosen-pembimbing](images/dosen-pembimbing.png)

Keterangan: Tampilan dosen pembimbing yang menampilkan daftar mahasiswa bimbingan dan catatan kehadiran.

![dosen-pengampu](images/dosen-pengampu.png)

Keterangan: Tampilan dosen pengampu untuk melihat daftar mata kuliah yang diampu dan absensi kelas.

![login-antarmuka](images/login-antarmuka.png)

Keterangan: Form login dengan pilihan peran (Admin / Dosen / Mahasiswa) dan input kredensial.

![mahasiswa-absensi](images/mahasiswa-absensi.png)

Keterangan: Halaman mahasiswa untuk melihat status absensi, hadir/izin/alpha, dan riwayat presensi.

![mahasiswa-krs-full](images/mahasiswa-krs-full.png)

Keterangan: Tampilan penuh KRS mahasiswa yang menampilkan mata kuliah terdaftar dan sks.

![mahasiswa-matakuliah](images/mahasiswa-matakuliah.png)

Keterangan: Daftar mata kuliah mahasiswa beserta informasi jadwal dan dosen pengampu.

![mahasiswa.krs](images/mahasiswa.krs.png)

Keterangan: Dialog atau tampilan KRS ringkas untuk memilih/mengajukan KRS pada semester berjalan.

![pilih-mode](images/pilih-mode.png)

Keterangan: Layar pilihan mode yang memungkinkan pengguna memilih peran/mode aplikasi.

