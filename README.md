# Health Intelligence Dashboard — Kota Bandung

Dashboard analitik untuk visualisasi dan pengelompokan ketersediaan tenaga medis pada fasilitas pelayanan kesehatan di Kota Bandung periode 2023–2025.

## Struktur folder

```text
dashboard_kmeans_bandung/
├── app.py
├── data_loader.py
├── visualizations.py
├── requirements.txt
├── README.md
└── Dataset_Final_Kesehatan_Bandung.xlsx
```

## Cara menjalankan di VS Code (Windows)

1. Ekstrak folder proyek.
2. Pastikan `Dataset_Final_Kesehatan_Bandung.xlsx` berada satu folder dengan `app.py`.
3. Buka folder proyek di VS Code.
4. Buka Terminal dan jalankan:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Jika perintah aktivasi PowerShell diblokir, jalankan terminal Command Prompt atau gunakan:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

## Catatan analisis

- Unit analisis: observasi fasilitas-tahun (354 baris).
- Variabel: dokter spesialis, dokter umum, dokter gigi, dokter gigi spesialis.
- Label cluster K=3 dan K=4 dibaca dari sheet `Hasil_K3` dan `Hasil_K4`.
- Evaluasi Elbow dan Silhouette dibaca dari sheet `Evaluasi_K`.
- Grafik sebaran cluster memakai proyeksi PCA dua dimensi untuk visualisasi. Label cluster tetap menggunakan hasil K-Means yang sudah tersedia di workbook.
- Cluster menggambarkan kemiripan karakteristik jumlah tenaga medis, bukan penilaian langsung kecukupan/kekurangan tenaga medis.
