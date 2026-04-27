# AIRNAV ATC Scheduling System

Sistem optimasi penjadwalan pegawai Air Traffic Controller (ATC) menggunakan **Harmony Search Algorithm**.

## Fitur Utama
- **Harmony Search Algorithm**: Mengoptimalkan jadwal untuk meminimalkan fatigue dan memenuhi hard/soft constraints.
- **Fatigue Management**: Perhitungan fatigue otomatis berdasarkan tipe shift (pagi, siang, malam) dan akumulasi hari kerja.
- **Constraint Handling**: Memperhatikan jam istirahat minimum (11 jam, 30 jam, 54 jam), batas jam kerja, dan pemerataan shift malam.
- **Interactive Dashboard**: Dibangun dengan Streamlit, menampilkan jadwal, grafik fatigue, dan perbandingan sebelum/sesudah optimasi.

## Cara Menjalankan

1. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan aplikasi Streamlit:
   ```bash
   streamlit run app.py
   ```
3. Buka browser pada URL yang tertera (biasanya `http://localhost:8501`).
