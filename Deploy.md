# Panduan Git dan Deploy

Aplikasi ini terdiri dari dashboard Streamlit, PostgreSQL, dan pipeline Apache Spark. PostgreSQL menyimpan tabel Gold hasil agregasi Spark; dashboard tidak memproses data mentah jutaan baris.

## 1. Kirim perubahan ke GitHub

Repository ini sudah terhubung ke `https://github.com/pakardata1/my_app.git`. Jangan jalankan `git init` atau `git remote add origin` lagi pada repository yang sudah ada.

```bash
git status
git add .
git commit -m "Update application"
git pull --rebase origin main
git push origin main
```

Jika `git pull` melaporkan branch divergen, `git pull --rebase origin main` menempatkan commit lokal di atas perubahan terbaru dari GitHub. Jika rebase berhenti karena konflik, selesaikan konflik, lalu jalankan:

```bash
git add <file-yang-sudah-diperbaiki>
git rebase --continue
git push origin main
```

Untuk salinan baru, clone repository terlebih dahulu:

```bash
git clone https://github.com/pakardata1/my_app.git
cd my_app
```

## 2. Deploy dengan Docker Compose (disarankan)

Gunakan VM atau host yang mendukung Docker Compose dan memiliki RAM yang cukup untuk Spark. Atur password database di environment—jangan simpan kredensial produksi di file yang dikomit atau di GitHub.

```bash
export POSTGRES_PASSWORD='ganti-dengan-password-kuat'
docker compose up -d --build postgres spark-master spark-worker-1 spark-worker-2
docker compose run --rm --service-ports pipeline
docker compose up -d dashboard
```

Dashboard tersedia pada `http://<alamat-server>:8501`. Pipeline dapat dijalankan kembali untuk memperbarui tabel Gold di PostgreSQL. Volume Docker `postgres_data` mempertahankan data database ketika kontainer dihentikan.

Atur firewall server: izinkan akses ke dashboard hanya untuk pengguna yang dituju, dan jangan membuka port PostgreSQL `5432` atau port internal Spark ke publik. Gunakan backup untuk volume database dan simpan password melalui secret manager pada deployment produksi.

Variabel yang dapat dikonfigurasi: `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_USER`, dan `POSTGRES_HOST_PORT`. Dashboard dan pipeline di dalam Compose menggunakan hostname database `postgres`.

## 3. Streamlit Community Cloud

Streamlit Community Cloud hanya menjalankan aplikasi Streamlit; layanan itu tidak menjalankan keseluruhan stack Docker Compose ini. Sebelum menggunakannya, siapkan PostgreSQL eksternal yang dapat dijangkau dari aplikasi, muat tabel Gold dengan `pipeline/load_postgres.py`, lalu sediakan kredensial database secara aman. Jangan mengarahkan aplikasi cloud ke PostgreSQL lokal di laptop.

Dashboard saat ini membaca pengaturan database dari environment (`POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`). Pastikan platform deployment menyediakan pengaturan tersebut sebelum memilih `dashboard/app.py` sebagai main file.
