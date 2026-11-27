## Buka Terminal di VS Code

Pilih menu:

Terminal → New Terminal

Jalankan:

    git init
    git add .
    git commit -m "Initial commit"


## Hubungkan dengan GitHub

1. Buka GitHub.
2. Buat repository bernama dashboard-course.
3. Kembali ke Terminal VS Code.
4. Jalankan perintah berikut (ganti USERNAME dengan username GitHub Anda).
   
   - git branch -M main
   - git remote add origin https://github.com/USERNAME/dashboard-course.git
   - git add .
   - git commit -m "Initial commit"
   - git push -u origin main


## Deploy ke Streamlit Cloud
Buka Streamlit Community Cloud ---> https://share.streamlit.io.

Pilih:

- Repository: dashboard-course
- Branch: main
- Main file path: folder/app.py

Klik Deploy.

## Alternatif Gratis Lainnya

| Platform | Jenis Aplikasi | Keterangan |
|---|---|---|
| [PythonAnywhere](https://www.pythonanywhere.com/) | Flask, Django | Gratis dengan batasan resource |
| [Oracle Cloud Always Free](https://www.oracle.com/cloud/free/) | Streamlit, Dash, Flask | VPS gratis dengan konfigurasi manual |
| [Vercel](https://vercel.com/) | Python API | Serverless, bukan hosting Streamlit langsung |
| [Northflank](https://northflank.com/) | Python, Docker | Free tier terbatas |
| [Netlify](https://www.netlify.com/) | Web frontend | Bukan untuk menjalankan Streamlit langsung |
| [Binder](https://mybinder.org/) | Jupyter Notebook | Gratis, sesi sementara |
| [Kaggle](https://www.kaggle.com/) | Notebook Python | Bukan hosting aplikasi permanen |
| [Google Cloud Run](https://cloud.google.com/run) | Streamlit, Dash, Flask | Kuota gratis, perlu memperhatikan billing |