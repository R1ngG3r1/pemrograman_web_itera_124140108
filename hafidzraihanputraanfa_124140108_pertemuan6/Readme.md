# Identitas

Tugas Praktikum Pertemuan 6 - Pyramid Framework 

| | |
|---|---|
| Nama | Hafidz Raihan Putra Anfa |
| NIM | 124140108 |
| Kelas | PAW RA |


## Deskripsi Aplikasi

Aplikasi ini adalah RESTful API berbasis Pyramid dengan database PostgreSQL. Aplikasi memiliki dua modul data, yaitu **Mahasiswa** (dari praktikum) dan **Matakuliah** (tugas), masing-masing dengan operasi CRUD lengkap dan respons berformat JSON.

Teknologi yang digunakan: Python 3.12, Pyramid 2.1 (server Waitress), PostgreSQL dengan driver `psycopg2-binary`, SQLAlchemy ORM, dan Alembic untuk migrasi.

### Komponen Utama

| Komponen | Lokasi | Keterangan |
|---|---|---|
| Model | `models/mahasiswa.py`, `models/matakuliah.py` | Model ORM dengan method `to_dict()`, didaftarkan di `models/__init__.py` |
| Migrasi | `alembic/versions/` | `20261125_create_mahasiswa_table.py` dan `20261125_create_matakuliah_table.py` |
| Seeding | `scripts/initialize_db.py` | 2 data mahasiswa dan 3 data mata kuliah, aman dijalankan berulang kali |
| Views | `views/mahasiswa.py`, `views/matakuliah.py` | View CRUD dengan renderer JSON |
| Routes | `routes.py` | Endpoint dengan predikat `request_method` |

Seluruh path komponen berada di dalam folder `pyramid_mahasiswa/`.

Kolom tabel `matakuliah`:

| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | Integer | Primary key, autoincrement |
| `kode_mk` | Text | Unique, not null (contoh: IF25-22014) |
| `nama_mk` | Text | Not null |
| `sks` | Integer | Not null, harus lebih dari 0 |
| `semester` | Integer | Not null, harus lebih dari 0 |

Modul Matakuliah memvalidasi field wajib (400 jika tidak lengkap), memastikan `sks` dan `semester` berupa bilangan bulat lebih dari 0, menolak `kode_mk` yang sudah dipakai, dan mengembalikan 404 jika ID tidak ditemukan.

### Daftar Endpoint

**Matakuliah**

| Method | URL | Keterangan | Status Code |
|---|---|---|---|
| GET | `/api/matakuliah` | Daftar seluruh mata kuliah | 200 |
| GET | `/api/matakuliah/{id}` | Detail mata kuliah berdasarkan ID | 200, 404 |
| POST | `/api/matakuliah` | Menambah mata kuliah baru | 200, 400 |
| PUT | `/api/matakuliah/{id}` | Memperbarui mata kuliah | 200, 400, 404 |
| DELETE | `/api/matakuliah/{id}` | Menghapus mata kuliah | 200, 404 |

**Mahasiswa**

| Method | URL | Keterangan | Status Code |
|---|---|---|---|
| GET | `/api/mahasiswa` | Daftar seluruh mahasiswa | 200 |
| GET | `/api/mahasiswa/{id}` | Detail mahasiswa berdasarkan ID | 200, 404 |
| POST | `/api/mahasiswa` | Menambah mahasiswa baru | 200, 400 |
| PUT | `/api/mahasiswa/{id}` | Memperbarui mahasiswa | 200, 400, 404 |
| DELETE | `/api/mahasiswa/{id}` | Menghapus mahasiswa | 200, 404 |


## Panduan Instalasi dan Menjalankan Program

Prasyarat: Python 3.10 ke atas dan PostgreSQL sudah terpasang.

**1. Masuk ke folder proyek, lalu buat dan aktifkan virtual environment**

```bash
cd hafidzraihanputraanfa_124140108_pertemuan6
python -m venv venv

# Windows (PowerShell)
venv\Scripts\Activate.ps1
# macOS / Linux
source venv/bin/activate
```

**2. Instal dependensi**

```bash
python -m pip install --upgrade pip setuptools
pip install -e ".[testing]"
pip install psycopg2-binary
```

**3. Buat database dan user di PostgreSQL**

```bash
psql -U postgres
```

```sql
CREATE DATABASE pyramid_mahasiswa;
CREATE USER pyramid_user WITH ENCRYPTED PASSWORD 'pyramid_pass';
GRANT ALL PRIVILEGES ON DATABASE pyramid_mahasiswa TO pyramid_user;
\c pyramid_mahasiswa
GRANT ALL ON SCHEMA public TO pyramid_user;
\q
```

**4. Atur koneksi database di `development.ini`**

```ini
sqlalchemy.url = postgresql+psycopg2://pyramid_user:pyramid_pass@localhost:5432/pyramid_mahasiswa
```

Catatan: prefiks `postgresql+psycopg2://` dipakai karena versi SQLAlchemy yang terpasang memakai driver `psycopg` (versi 3) secara bawaan jika hanya ditulis `postgresql://`.

**5. Jalankan migrasi database dan isi data awal**

```bash
alembic -c development.ini upgrade head
python -m pyramid_mahasiswa.scripts.initialize_db development.ini
```

**6. Jalankan server**

```bash
pserve development.ini --reload
```

Server berjalan di `http://localhost:6543`.

**7. Uji endpoint (terminal baru)**

```bash
curl.exe -X GET http://localhost:6543/api/matakuliah
curl.exe -X GET http://localhost:6543/api/matakuliah/1
```

Untuk POST dan PUT di PowerShell, kirim JSON lewat pipa:

```powershell
'{"kode_mk":"IF25-99999","nama_mk":"Mata Kuliah Uji","sks":2,"semester":4}' | curl.exe -X POST http://localhost:6543/api/matakuliah -H "Content-Type: application/json" -d "@-"
```


## Screenshot Hasil Pengujian

Pengujian dilakukan dengan cURL pada server lokal. Setiap gambar memuat perintah beserta hasilnya, dan keenam gambar mencakup seluruh endpoint Mahasiswa dan Matakuliah.

### Mahasiswa

**1. GET semua mahasiswa dan GET detail mahasiswa**

![GET mahasiswa](Screenshoot/Mahasiswa-get.png)

**2. POST mahasiswa baru dan POST dengan field tidak lengkap (400)**

![POST mahasiswa](Screenshoot/Mahasiswa-post.png)

**3. PUT, DELETE, dan GET mahasiswa yang sudah dihapus (404)**

![PUT dan DELETE mahasiswa](Screenshoot/Mahasiswa-putdandelete.png)

### Matakuliah

**4. GET semua matakuliah dan GET detail matakuliah**

![GET matakuliah](Screenshoot/Matakuliah-get.png)

**5. POST matakuliah baru, POST field tidak lengkap (400), dan POST sks bernilai 0 (400)**

![POST matakuliah](Screenshoot/Matakuliah-post.png)

**6. PUT, DELETE, dan GET matakuliah yang sudah dihapus (404)**

![PUT dan DELETE matakuliah](Screenshoot/Matakuliah-putdandelete.png)


## Berkas yang Tidak Diunggah ke GitHub

Berkas `.gitignore` sudah mendaftarkan direktori virtual environment, database SQLite lokal, dan cache Python berikut:

```
venv/
*.sqlite
__pycache__/
*.pyc
```