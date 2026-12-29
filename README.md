# Data Preparation & Pipeline Project

Project ini membangun alur pengolahan data (*data pipeline*) berbasis Python dan Pandas untuk mengolah dataset otomotif mentah (*structured/tabular*) hingga menjadi *processed dataset* yang bersih dan siap digunakan pada tahap analisis data atau pemodelan AI.

---

## 1. Deskripsi Singkat Dataset
Dataset otomotif yang memuat informasi spesifikasi teknis, dimensi fisik, tipe mesin, sistem bahan bakar, sistem penggerak roda, serta harga kendaraan.

## 2. Sumber Dataset
Dataset Sesi 3 — AI Engineering Bootcamp (ReWork), menggunakan file `automobileEDA_dirty_training.csv` sebagai input utama.

---

## 3. Struktur Folder Project
```text
data-pipeline-assignment/
├── data/
│   ├── raw/
│   │   └── automobileEDA_dirty_training.csv
│   └── processed/
│       └── automobileEDA_processed.csv
├── src/
│   └── pipeline.py
├── documentation/
│   └── data-flow-diagram.png
├── README.md
└── requirements.txt
```

---

## 4. Kondisi Awal Dataset
Berdasarkan hasil pemeriksaan awal (*data inspection*) di terminal terhadap `automobileEDA_dirty_training.csv`:
- **Ukuran awal:** 205 baris dan 30 kolom.
- **Tipe data:** Terdiri dari kolom bertipe numerik (`int64`, `float64`) dan teks/kategorikal (`str`/`object`).
- **Jumlah missing values:** Total 17 sel kosong yang tersebar di 7 kolom.
- **Jumlah duplicate records:** 4 baris data terduplikasi.

## 5. Permasalahan yang Ditemukan
1. **Missing values pada 7 kolom:**
   - `transaction_date`: 2
   - `make`: 2
   - `num-of-doors`: 2
   - `stroke`: 4
   - `horsepower`: 3
   - `price`: 3
   - `horsepower-binned`: 1
2. **Duplicate records:** Terdapat 4 baris duplikat.
3. **Tipe data & format tanggal belum sesuai:** Kolom `transaction_date` masih bertipe teks (`str`) dengan format penulisan yang tidak seragam (`2025-01-01`, `02/01/2025`, `01-03-2025`, `04-Jan-2025`).
4. **Penulisan kategori tidak konsisten:**
   - `make`: perbedaan huruf kapital (`'alfa-romero'` vs `'ALFA-ROMERO'`, `'audi'` vs `'Audi'`, `'bmw'` vs `'BMW'`) dan spasi berlebih (`'dodge  '`, `'mercury  '`, `'porsche  '`).
   - `body-style`: `'sedan'`, `'SEDAN'`, `'Sedan'`.
   - `drive-wheels`: `'rwd'` vs `'RWD'`, `'AWD'`.
   - `fuel-system`: `'mpfi'`, `'MPFI'`, `'Mpfi'`.
5. **Skala numerik belum seragam & kategori masih berupa teks:** Fitur numerik memiliki rentang nilai yang jauh berbeda (contohnya `price` vs `horsepower`), serta kolom kategorikal seperti `drive-wheels` masih berbentuk teks.

---

## 6. Data Cleaning dan Alasannya

| Permasalahan | Kolom yang Dibersihkan | Metode Cleaning | Alasan Pemilihan Metode |
| :--- | :--- | :--- | :--- |
| Baris terduplikasi | Seluruh kolom | `drop_duplicates()` | Menghapus 4 baris ganda agar tidak menimbulkan bias pada analisis atau model. |
| Format & spasi kategori | `make`, `aspiration`, `num-of-doors`, `body-style`, `drive-wheels`, `engine-location`, `engine-type`, `num-of-cylinders`, `fuel-system`, `horsepower-binned` | `.str.strip().str.lower()` | Menghapus spasi berlebih dan menyeragamkan huruf kecil agar kategori yang sama tidak terbaca berbeda. |
| Format & tipe tanggal | `transaction_date` | `pd.to_datetime(..., format="mixed")` + `ffill().bfill()` | Menyeragamkan seluruh format tanggal ke tipe `datetime` dan mengisi 2 nilai kosong dari baris terdekat. |
| Missing values numerik | `stroke`, `horsepower`, `price` | Imputasi **Median** | Median lebih tahan terhadap *outlier* dibanding rata-rata (*mean*) serta mempertahankan jumlah baris data. |
| Missing values kategorikal | `make`, `num-of-doors`, `horsepower-binned` | Imputasi **Modus** | Mengisi data kosong dengan kategori terbanyak agar tidak perlu membuang data. |

---

## 7. Data Transformation
1. **Normalisasi (Min-Max Scaling):**
   - **Kolom:** `price` dan `horsepower`.
   - **Alasan:** Menyamakan skala nilai ke rentang `0` hingga `1` agar fitur bernilai besar tidak mendominasi proses analisis atau pemodelan.
   - **Kolom baru:** `price_normalized` dan `horsepower_normalized`.
2. **Encoding (One-Hot Encoding):**
   - **Kolom:** `drive-wheels`.
   - **Alasan:** Mengubah fitur kategorikal nominal menjadi angka biner (`0` dan `1`) agar dapat diproses oleh algoritma *machine learning* tanpa menimbulkan asumsi urutan palsu.
   - **Kolom baru:** `drive_wheels_4wd`, `drive_wheels_awd`, `drive_wheels_fwd`, dan `drive_wheels_rwd`.

## 8. Contoh Hasil Sebelum dan Sesudah Transformasi

| Kolom Asli | Nilai Sebelum Transformasi | Kolom Hasil Transformasi | Nilai Sesudah Transformasi |
| :--- | :--- | :--- | :--- |
| `horsepower` | `111.0` | `horsepower_normalized` | `0.294393` |
| `horsepower` | `154.0` | `horsepower_normalized` | `0.495327` |
| `drive-wheels` | `rwd` | `drive_wheels_rwd` | `1` (kolom drive lain `0`) |
| `drive-wheels` | `fwd` | `drive_wheels_rwd` | `0` (`drive_wheels_fwd` = `1`) |
| `drive-wheels` | `4wd` | `drive_wheels_rwd` | `0` (`drive_wheels_4wd` = `1`) |

---

## 9. Jumlah Data Sebelum dan Sesudah Diproses
- **Sebelum diproses (`raw`):** 205 baris × 30 kolom (17 *missing values*, 4 duplikat)
- **Sesudah diproses (`processed`):** 201 baris × 36 kolom (0 *missing values*, 0 duplikat)

---

## 10. Penjelasan Singkat Alur ETL
Pipeline di dalam `src/pipeline.py` berjalan secara *end-to-end* mengikuti konsep ETL:
- **Extract (`load_data`):** Membaca dataset mentah dari `data/raw/automobileEDA_dirty_training.csv` tanpa mengubah file aslinya.
- **Transform (`inspect_data`, `clean_data`, `transform_data`):** Melakukan inspeksi data awal, pembersihan data, normalisasi numerik, dan encoding kategorikal.
- **Load (`save_data`):** Menyimpan hasil akhir secara otomatis ke `data/processed/automobileEDA_processed.csv`.

![Data Flow Diagram](documentation/data-flow-diagram.png)

---

## 11. Cara Menginstal Dependency
Jalankan perintah berikut di terminal:
```bash
pip install -r requirements.txt
```
*(Jika perintah `pip` tidak dikenali di Windows, gunakan `python -m pip install -r requirements.txt`)*

## 12. Cara Menjalankan `pipeline.py`
Pastikan terminal berada di folder root project (`data-pipeline-assignment`), lalu jalankan:
```bash
python src/pipeline.py
```

## 13. Lokasi Processed Dataset
Setelah `pipeline.py` selesai dijalankan tanpa error, hasil akhir otomatis tersimpan di:
```text
data/processed/automobileEDA_processed.csv
```