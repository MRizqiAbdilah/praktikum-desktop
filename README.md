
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

Berikut beberapa screenshot / aset yang ada di folder `images`:

![admin-matakuliah](images/admin-matakuliah.png)

![admin-pembimbing](images/admin-pembimbing.png)

![dosen-pembimbing](images/dosen-pembimbing.png)

![dosen-pengampu](images/dosen-pengampu.png)

![login-antarmuka](images/login-antarmuka.png)

![mahasiswa-absensi](images/mahasiswa-absensi.png)

![mahasiswa-krs-full](images/mahasiswa-krs-full.png)

![mahasiswa-matakuliah](images/mahasiswa-matakuliah.png)

![mahasiswa.krs](images/mahasiswa.krs.png)

![pilih-mode](images/pilih-mode.png)

