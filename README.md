# ✈️ AIRNAV ATC Scheduling System V2

Sistem Penjadwalan ATC (Air Traffic Controller) berbasis AI dengan Multi-Algorithm Approach.  
Berdasarkan spesifikasi **COMPUTING AIRnav.pdf** — Fatigue Management 2025-2029.

## 🚀 Fitur Utama

- **1000 Pegawai Random** — ID unik (ATC-0001), inisial random, sektor TWR/APP
- **Jadwal Bulanan** — 30 hari dengan format cell: Pt1, St2, Mt1, L, CT, DK, SK
- **3 Kategori Traffic** — HIGH (6 shift), MEDIUM (3 shift), LOW (2 shift)
- **Multi-Algorithm Approach:**
  1. Random Generator — jadwal acak awal (dengan pelanggaran)
  2. Probabilistic Simulation — distribusi cuti/diklat/sakit realistis
  3. Harmony Search Algorithm — optimasi metaheuristic (mandatory)
- **Hard Constraints** — 8 aturan dari Fatigue Management (rest 11 jam, max 5 hari berturut, dll)
- **Visualisasi** — Fatigue chart, Convergence graph, Before/After comparison

## 📦 Instalasi

```bash
pip install -r requirements.txt
```

## ▶️ Menjalankan

```bash
streamlit run app.py
```

Buka http://localhost:8501

## 📁 Struktur File

```
atc-scheduler/
├── app.py              # UI Streamlit (main)
├── config.py           # Konfigurasi shift, constraint, parameter
├── data_generator.py   # Random employee & leave generator
├── engine.py           # Scheduling engine (Random + Rule-Based + HSA)
├── requirements.txt    # Dependencies
└── README.md
```

## 🔧 Cara Pakai

1. Pilih **Traffic Category** (HIGH/MEDIUM/LOW)
2. Atur **Jumlah Pegawai** (10-1000)
3. Klik **GENERATE DATA & SCHEDULE** → jadwal random (banyak violations)
4. Klik **RUN OPTIMIZATION** → Harmony Search memperbaiki jadwal
5. Lihat hasilnya di tab Fatigue Analysis, Optimization Result, dll

## 📋 Hard Constraints (dari PDF)

| Rule | HIGH | LOW/MEDIUM |
|------|------|------------|
| Max jam/shift | 8 jam | 12 jam |
| Max hari berturut | 5 hari | 6 hari |
| Max jam/minggu | 40 jam | 60 jam |
| Rest antar shift | 11 jam | 11 jam |
| Max malam berturut | 2 malam | 2 malam |
| Rest setelah 1 malam | 30 jam | 30 jam |
| Rest setelah 2 malam | 54 jam | 54 jam |
