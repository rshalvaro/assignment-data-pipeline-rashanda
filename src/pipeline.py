import os
import pandas as pd
import numpy as np


# 1. EXTRACT: Membaca dataset mentah
def load_data(filepath):
    df = pd.read_csv(filepath)
    print(f"[EXTRACT] Dataset berhasil dimuat dari: {filepath}")
    return df


# 2. INSPECT: Memeriksa kondisi awal dataset
def inspect_data(df):
    print("\n================ DATA INSPECTION ================")
    print("5 Baris Pertama:\n", df.head(), "\n")
    print(f"Ukuran Awal (Baris, Kolom): {df.shape}\n")
    print("Nama & Tipe Data Kolom:\n", df.dtypes, "\n")

    missing = df.isnull().sum()
    print("Kolom dengan Missing Values:\n", missing[missing > 0], "\n")
    print(f"Jumlah Duplicate Records: {df.duplicated().sum()}\n")

    print("Nilai Unik Kolom Kategorikal:")
    cat_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in cat_cols:
        if col != "transaction_date":
            print(f"- {col}: {df[col].unique()}")


# 3. CLEAN: Membersihkan data
def clean_data(df):
    print("\n================ DATA CLEANING ================")
    df_clean = df.copy()

    rows_before = len(df_clean)
    missing_before = df_clean.isnull().sum().sum()
    duplicates_count = df_clean.duplicated().sum()

    # a. Hapus baris duplikat
    df_clean = df_clean.drop_duplicates().reset_index(drop=True)

    # b. Rapikan spasi & penyeragaman huruf kecil pada kolom kategorikal
    cat_cols = [
        "make", "aspiration", "num-of-doors", "body-style",
        "drive-wheels", "engine-location", "engine-type",
        "num-of-cylinders", "fuel-system", "horsepower-binned"
    ]
    for col in cat_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].astype("string").str.strip().str.lower()

    # c. Perbaiki format & tipe data transaction_date
    df_clean["transaction_date"] = pd.to_datetime(
        df_clean["transaction_date"], format="mixed", errors="coerce"
    )
    df_clean["transaction_date"] = df_clean["transaction_date"].ffill().bfill()

    # d. Tangani missing values numerik dengan median (tahan terhadap outlier)
    num_missing_cols = ["stroke", "horsepower", "price"]
    for col in num_missing_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())

    # e. Tangani missing values kategorikal dengan modus (nilai terbanyak)
    cat_missing_cols = ["make", "num-of-doors", "horsepower-binned"]
    for col in cat_missing_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

    rows_after = len(df_clean)
    missing_after = df_clean.isnull().sum().sum()

    print(f"Jumlah data sebelum cleaning : {rows_before} baris")
    print(f"Jumlah data sesudah cleaning : {rows_after} baris")
    print(f"Duplicate records dihapus    : {duplicates_count} baris")
    print(f"Total missing values sebelum : {missing_before}")
    print(f"Total missing values sesudah : {missing_after}")
    print("Kolom yang dibersihkan       : transaction_date, stroke, horsepower, price, dan kolom kategorikal")

    return df_clean


# 4. TRANSFORM: Normalisasi (Min-Max Scaling) & Encoding
def transform_data(df):
    print("\n================ DATA TRANSFORMATION ================")
    df_trans = df.copy()

    # a. Normalisasi Min-Max Scaling pada kolom 'price' dan 'horsepower'
    for col in ["price", "horsepower"]:
        min_val = df_trans[col].min()
        max_val = df_trans[col].max()
        df_trans[f"{col}_normalized"] = (df_trans[col] - min_val) / (max_val - min_val)

    # b. One-Hot Encoding pada kolom kategorikal 'drive-wheels'
    encoded_dw = pd.get_dummies(df_trans["drive-wheels"], prefix="drive_wheels", dtype=int)
    df_trans = pd.concat([df_trans, encoded_dw], axis=1)

    print("Contoh Perbandingan Sebelum & Sesudah Normalisasi (5 baris pertama):")
    print(df_trans[["price", "price_normalized", "horsepower", "horsepower_normalized"]].head(), "\n")

    print("Contoh Perbandingan Sebelum & Sesudah Encoding 'drive-wheels' (5 baris pertama):")
    encoded_cols = ["drive-wheels"] + list(encoded_dw.columns)
    print(df_trans[encoded_cols].head(), "\n")

    return df_trans


# 5. LOAD: Simpan hasil ke data/processed/
def save_data(df, output_path):
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"[LOAD] Processed dataset berhasil disimpan ke: {output_path}")


# MAIN PIPELINE (End-to-End)
def run_pipeline():
    raw_path = "data/raw/automobileEDA_dirty_training.csv"
    processed_path = "data/processed/automobileEDA_processed.csv"

    df = load_data(raw_path)
    inspect_data(df)
    df_clean = clean_data(df)
    df_transformed = transform_data(df_clean)
    save_data(df_transformed, processed_path)


if __name__ == "__main__":
    run_pipeline()