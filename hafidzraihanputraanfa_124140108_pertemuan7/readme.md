# Identitas

Tugas Praktikum Pertemuan 7 - Basis Data dengan Pyramid

| | |
|---|---|
| Nama | Hafidz Raihan Putra Anfa |
| NIM | 124140108 |
| Kelas | PAW RA |

## Deskripsi Aplikasi

Library API adalah REST API untuk mengelola data penulis dan buku. Kedua sumber daya mendukung operasi tambah, baca daftar, baca detail, ubah, dan hapus. Respons API menggunakan format JSON.

Aplikasi menggunakan Python 3.12, Pyramid, Waitress, PostgreSQL dengan driver `psycopg2-binary`, SQLAlchemy, Alembic, dan Marshmallow.

### Relasi Model

Satu penulis (`Author`) dapat memiliki banyak buku (`Book`). Setiap buku wajib memiliki satu penulis. Kolom `books.author_id` adalah foreign key yang menunjuk ke `authors.id`.

Saat buku ditambah atau diubah, service memeriksa bahwa penulis dengan ID tersebut ada. API mengembalikan `422 Unprocessable Entity` jika penulis tidak ditemukan. API mengembalikan `409 Conflict` jika penulis masih memiliki buku saat diminta untuk dihapus.

### Komponen Utama

| Komponen | Lokasi | Keterangan |
|---|---|---|
| Model | `library_api/library_api/models/catalog.py` | Model penulis, buku, dan relasi satu ke banyak |
| Migrasi | `library_api/library_api/alembic/versions/20261206_25e133b450df.py` | Membuat tabel dan foreign key |
| Schema | `library_api/library_api/schemas.py` | Memvalidasi input dan membentuk respons JSON |
| Service | `library_api/library_api/services.py` | Menjalankan CRUD dan aturan relasi |
| View | `library_api/library_api/views/catalog.py` | Menangani request dan respons HTTP |
| Routes | `library_api/library_api/routes.py` | Mendaftarkan rute penulis dan buku |
| Tes | `library_api/tests/test_catalog.py` | Menguji CRUD, relasi, dan penulis yang tidak ditemukan |

### Daftar Endpoint

Ganti `{resource}` dengan `authors` atau `books`.

| Method | URL | Keterangan | Status sukses |
|---|---|---|---|
| GET | `/api/v1/{resource}` | Membaca daftar | `200 OK` |
| GET | `/api/v1/{resource}/{id}` | Membaca detail | `200 OK` |
| POST | `/api/v1/{resource}` | Menambah data | `201 Created` |
| PUT | `/api/v1/{resource}/{id}` | Memperbarui data | `200 OK` |
| DELETE | `/api/v1/{resource}/{id}` | Menghapus data | `204 No Content` |

Body JSON penulis berisi `name`. Body JSON buku berisi `title`, `publication_year`, dan `author_id`. Untuk `POST` dan `PUT`, kirim semua field yang wajib diisi. Field `id` diisi oleh database dan muncul pada respons.

JSON yang rusak mendapat `400 Bad Request`. Input yang gagal validasi mendapat `422 Unprocessable Entity`. ID data yang tidak ditemukan mendapat `404 Not Found`.

## Panduan Instalasi dan Menjalankan Program

### 1. Buat virtual environment dan pasang dependensi

Gunakan Python 3.12. Jalankan perintah berikut dari folder `_pertemuan7` melalui PowerShell.

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
cd .\library_api
python -m pip install -e ".[testing]"
```

### 2. Siapkan database PostgreSQL

Pastikan PostgreSQL berjalan. Jika database `library_api_db` belum ada, buat dengan perintah berikut.

```powershell
psql -h localhost -U postgres -d postgres -c "CREATE DATABASE library_api_db;"
```

Dari folder `library_api` yang berisi `development.ini`, salin `.env.example` menjadi `.env` saat menyiapkan proyek untuk pertama kali.

```powershell
Copy-Item .env.example .env
```

Isi `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, dan `DB_PASSWORD` di `.env` sesuai konfigurasi PostgreSQL lokal.

### 3. Terapkan migrasi dan jalankan server

```powershell
alembic -c development.ini upgrade head
pserve development.ini
```

Server berjalan di `http://localhost:6543`. Biarkan terminal server terbuka dan jalankan perintah berikut dari terminal kedua untuk mengecek API.

```powershell
curl.exe -i http://localhost:6543/api/v1/authors
curl.exe -i http://localhost:6543/api/v1/books
```

### 4. Jalankan pengujian otomatis

Dari folder `library_api`, jalankan:

```powershell
python -m pytest -q
```

Hasil pengujian lokal adalah **8 tes lulus**, termasuk pengujian CRUD penulis, CRUD buku dan relasinya, serta validasi ID penulis.

## Screenshot Hasil Pengujian

### Migrasi PostgreSQL

**Revisi Alembic dan daftar tabel PostgreSQL**

![Revisi Alembic dan daftar tabel](Dokumentasi/migrasi.png)

### Penulis

**1. POST penulis baru**

![POST penulis](Dokumentasi/penulis-post.png)

**2. GET daftar penulis dan GET detail penulis**

![GET penulis](Dokumentasi/penulis-get.png)

**3. PUT penulis, DELETE penulis, dan GET setelah dihapus**

![PUT dan DELETE penulis](Dokumentasi/penulis-putdandelete.png)

### Buku

**4. POST buku dengan ID penulis yang valid**

![POST buku](Dokumentasi/buku-post.png)

**5. GET daftar buku dan GET detail buku**

![GET buku](Dokumentasi/buku-get.png)

**6. PUT buku, uji penolakan hapus penulis yang masih terkait, dan DELETE buku**

![PUT dan DELETE buku serta pengujian relasi](Dokumentasi/buku-putdandelete.png)

### Pytest

**Hasil pengujian otomatis**

![Hasil pytest](Dokumentasi/pytest.png)

## Berkas yang Tidak Diunggah ke GitHub

Sertakan `.env.example` sebagai contoh konfigurasi. Simpan `.env` yang berisi kredensial di komputer lokal. Abaikan berkas dan direktori berikut di Git.

```gitignore
.env
venv/
__pycache__/
.pytest_cache/
node_modules/
*.pyc
*.sqlite
```