"""
database.py
===========
Modul manajemen basis data SQLite (database.db) untuk Sistem Penentuan Harga Rumah.
Menyimpan data sampel rumah (dataset) dan seluruh riwayat perhitungan secara permanen.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
import pandas as pd

DB_PATH = Path(__file__).resolve().parent / "database.db"
CSV_PATH = Path(__file__).resolve().parent / "dataset.csv"


def get_connection() -> sqlite3.Connection:
    """Membuka koneksi ke file database.db SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Menginisialisasi tabel database dan mengisi data awal jika kosong."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Tabel Dataset Rumah
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS dataset_rumah (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode_rumah TEXT UNIQUE NOT NULL,
                jarak_pusat_kota_km REAL NOT NULL,
                luas_tanah_m2 REAL NOT NULL,
                luas_bangunan_m2 REAL NOT NULL,
                harga_aktual INTEGER NOT NULL,
                harga_prediksi_fuzzy INTEGER NOT NULL
            )
            """
        )

        # 2. Tabel Riwayat Perhitungan Estimasi
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS riwayat_estimasi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                waktu TEXT NOT NULL,
                jarak_km REAL NOT NULL,
                luas_tanah_m2 REAL NOT NULL,
                luas_bangunan_m2 REAL NOT NULL,
                aturan_aktif INTEGER NOT NULL,
                estimasi_harga_juta REAL NOT NULL,
                estimasi_harga_rp INTEGER NOT NULL,
                kategori TEXT NOT NULL
            )
            """
        )

        # Cek apakah tabel dataset_rumah masih kosong
        cursor.execute("SELECT COUNT(*) FROM dataset_rumah")
        jumlah = cursor.fetchone()[0]

        # Jika masih kosong dan ada file dataset.csv, impor datanya
        if jumlah == 0 and CSV_PATH.exists():
            df_csv = pd.read_csv(CSV_PATH)
            for _, r in df_csv.iterrows():
                cursor.execute(
                    """
                    INSERT OR IGNORE INTO dataset_rumah (
                        kode_rumah, jarak_pusat_kota_km, luas_tanah_m2,
                        luas_bangunan_m2, harga_aktual, harga_prediksi_fuzzy
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r["Kode_Rumah"],
                        float(r["Jarak_Pusat_Kota_km"]),
                        float(r["Luas_Tanah_m2"]),
                        float(r["Luas_Bangunan_m2"]),
                        int(r["Harga_Aktual"]),
                        int(r["Harga_Prediksi_Fuzzy"])
                    )
                )
        conn.commit()


def simpan_riwayat(hasil: dict, waktu: str) -> int:
    """Menyimpan satu riwayat perhitungan estimasi ke SQLite."""
    init_db()
    inp = hasil["input"]
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO riwayat_estimasi (
                waktu, jarak_km, luas_tanah_m2, luas_bangunan_m2,
                aturan_aktif, estimasi_harga_juta, estimasi_harga_rp, kategori
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                waktu,
                float(inp["jarak"]),
                float(inp["tanah"]),
                float(inp["bangunan"]),
                len(hasil["aturan_aktif"]),
                float(hasil["harga_juta"]),
                int(hasil["harga_rupiah"]),
                str(hasil["kategori"])
            )
        )
        conn.commit()
        return cursor.lastrowid


def ambil_semua_riwayat() -> pd.DataFrame:
    """Mengambil seluruh data riwayat perhitungan dari SQLite."""
    init_db()
    with get_connection() as conn:
        query = """
            SELECT 
                id as "ID",
                waktu as "Waktu",
                jarak_km as "Jarak (km)",
                luas_tanah_m2 as "Luas Tanah (m²)",
                luas_bangunan_m2 as "Luas Bangunan (m²)",
                aturan_aktif as "Aturan Aktif",
                estimasi_harga_rp as "Estimasi Harga (Rp)",
                kategori as "Kategori"
            FROM riwayat_estimasi
            ORDER BY id DESC
        """
        return pd.read_sql_query(query, conn)


def hapus_riwayat_by_id(riwayat_id: int) -> bool:
    """Menghapus satu data riwayat dari tabel riwayat_estimasi berdasarkan ID."""
    init_db()
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM riwayat_estimasi WHERE id = ?", (int(riwayat_id),))
        conn.commit()
        return cursor.rowcount > 0


def hapus_semua_riwayat():
    """Mengosongkan seluruh data pada tabel riwayat_estimasi."""
    init_db()
    with get_connection() as conn:
        conn.execute("DELETE FROM riwayat_estimasi")
        conn.commit()


def ambil_dataset() -> pd.DataFrame:
    """Mengambil seluruh data sampel dari tabel dataset_rumah."""
    init_db()
    with get_connection() as conn:
        query = """
            SELECT 
                id as ID,
                kode_rumah as Kode_Rumah,
                jarak_pusat_kota_km as Jarak_Pusat_Kota_km,
                luas_tanah_m2 as Luas_Tanah_m2,
                luas_bangunan_m2 as Luas_Bangunan_m2,
                harga_aktual as Harga_Aktual,
                harga_prediksi_fuzzy as Harga_Prediksi_Fuzzy
            FROM dataset_rumah
            ORDER BY id ASC
        """
        return pd.read_sql_query(query, conn)


def tambah_data_rumah(kode_rumah: str, jarak: float, tanah: float, bangunan: float, harga_aktual: int, harga_prediksi: int):
    """Menambahkan data sampel rumah baru ke database SQLite."""
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT OR REPLACE INTO dataset_rumah (
                kode_rumah, jarak_pusat_kota_km, luas_tanah_m2,
                luas_bangunan_m2, harga_aktual, harga_prediksi_fuzzy
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (kode_rumah, float(jarak), float(tanah), float(bangunan), int(harga_aktual), int(harga_prediksi))
        )
        conn.commit()


if __name__ == "__main__":
    init_db()
    print("Database SQLite berhasil diinisialisasi di:", DB_PATH)
    print("Jumlah dataset:", len(ambil_dataset()))
