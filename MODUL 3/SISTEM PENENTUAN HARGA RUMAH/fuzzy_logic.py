"""
fuzzy_logic.py
==============
Modul perhitungan Sistem Penentuan Harga Rumah dengan metode Fuzzy Mamdani.

File ini HANYA berisi logika perhitungan (tanpa tampilan), sehingga dapat dipakai
oleh aplikasi Streamlit (app.py), notebook Google Colab, dan skrip pengujian.

Tahapan Mamdani yang diimplementasikan secara manual (tanpa library fuzzy):
  1. Fuzzifikasi          -> derajat keanggotaan tiap himpunan fuzzy
  2. Evaluasi aturan      -> operator AND = MIN  (nilai alpha-predikat)
  3. Implikasi            -> MIN (memotong himpunan konsekuen pada nilai alpha)
  4. Agregasi             -> MAX antar seluruh hasil implikasi
  5. Defuzzifikasi        -> Centroid (titik berat) -> estimasi harga

Satuan harga di dalam perhitungan adalah JUTA RUPIAH (semesta 1 - 23).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# 1. Semesta pembicaraan (rentang nilai) setiap variabel
# ---------------------------------------------------------------------------
SEMESTA = {
    "lokasi":   (0.0,  50.0),   # jarak dari pusat kota (km)
    "tanah":    (36.0, 200.0),  # luas tanah (m²)
    "bangunan": (21.0, 150.0),  # luas bangunan (m²)
    "harga":    (23.0, 2000.0), # harga rumah (juta rupiah: 23 Jt s/d 2 Miliar)
}

NAMA_VARIABEL = {
    "lokasi":   "Lokasi (jarak dari pusat kota, km)",
    "tanah":    "Luas Tanah (m²)",
    "bangunan": "Luas Bangunan (m²)",
    "harga":    "Harga Rumah (Juta Rp / Miliar)",
}

# ---------------------------------------------------------------------------
# 2. Fungsi keanggotaan: ("tri", (a,b,c)) atau ("trap", (a,b,c,d))
# ---------------------------------------------------------------------------
FUNGSI_KEANGGOTAAN = {
    "lokasi": {
        "Sangat Strategis": ("trap", (0,  0,  10, 20)),
        "Strategis":        ("tri",  (10, 25, 40)),
        "Tidak Strategis":  ("trap", (30, 40, 50, 50)),
    },
    "tanah": {
        "Kecil":  ("trap", (36,  36,  60,  100)),
        "Sedang": ("tri",  (72,  120, 168)),
        "Luas":   ("trap", (140, 170, 200, 200)),
    },
    "bangunan": {
        "Sempit": ("trap", (21,  21,  36,  60)),
        "Sedang": ("tri",  (45,  80,  115)),
        "Luas":   ("trap", (90,  115, 150, 150)),
    },
    "harga": {
        "Sangat Murah": ("trap", (23.0, 23.0, 120.0, 350.0)),
        "Murah":        ("tri",  (200.0, 500.0, 850.0)),
        "Normal":       ("tri",  (650.0, 1000.0, 1350.0)),
        "Mahal":        ("tri",  (1150.0, 1500.0, 1800.0)),
        "Sangat Mahal": ("trap", (1600.0, 1850.0, 2000.0, 2000.0)),
    },
}

URUTAN_HARGA = ["Sangat Murah", "Murah", "Normal", "Mahal", "Sangat Mahal"]


class InputTidakValid(ValueError):
    """Dilempar ketika input pengguna kosong, bukan angka, atau di luar rentang."""


def trapmf(x, a, b, c, d):
    """Fungsi keanggotaan trapesium. Bila a==b atau c==d, sisi tersebut tegak (bahu)."""
    x = np.asarray(x, dtype=float)
    kiri = np.ones_like(x) if b == a else (x - a) / (b - a)
    kanan = np.ones_like(x) if d == c else (d - x) / (d - c)
    return np.clip(np.minimum(kiri, kanan), 0.0, 1.0)


def trimf(x, a, b, c):
    """Fungsi keanggotaan segitiga."""
    x = np.asarray(x, dtype=float)
    kiri = (x - a) / (b - a)
    kanan = (c - x) / (c - b)
    return np.clip(np.minimum(kiri, kanan), 0.0, 1.0)


def derajat(variabel: str, label: str, x):
    """Derajat keanggotaan nilai x pada himpunan `label` milik `variabel`."""
    jenis, p = FUNGSI_KEANGGOTAAN[variabel][label]
    return trimf(x, *p) if jenis == "tri" else trapmf(x, *p)


# ---------------------------------------------------------------------------
# 3. Rule base: 27 aturan IF-THEN
# ---------------------------------------------------------------------------
LABEL_LOKASI = ["Sangat Strategis", "Strategis", "Tidak Strategis"]
LABEL_TANAH = ["Kecil", "Sedang", "Luas"]
LABEL_BANGUNAN = ["Sempit", "Sedang", "Luas"]

# Skor kontribusi tiap himpunan terhadap harga (semakin besar -> harga semakin tinggi)
SKOR_LOKASI = {"Sangat Strategis": 2, "Strategis": 1, "Tidak Strategis": 0}
SKOR_TANAH = {"Kecil": 0, "Sedang": 1, "Luas": 2}
SKOR_BANGUNAN = {"Sempit": 0, "Sedang": 1, "Luas": 2}

# Total skor (0-6) -> konsekuen harga. Pemetaan simetris dan monoton naik.
PETA_SKOR_HARGA = {0: "Sangat Murah", 1: "Sangat Murah", 2: "Murah", 3: "Normal",
                   4: "Mahal", 5: "Sangat Mahal", 6: "Sangat Mahal"}


def bangun_rule_base() -> list[dict]:
    """Membentuk 27 aturan dari kombinasi 3 x 3 x 3 himpunan fuzzy input."""
    aturan, no = [], 1
    for lok in LABEL_LOKASI:
        for tnh in LABEL_TANAH:
            for bgn in LABEL_BANGUNAN:
                skor = SKOR_LOKASI[lok] + SKOR_TANAH[tnh] + SKOR_BANGUNAN[bgn]
                aturan.append({"no": no, "lokasi": lok, "tanah": tnh, "bangunan": bgn,
                               "harga": PETA_SKOR_HARGA[skor]})
                no += 1
    return aturan


RULE_BASE = bangun_rule_base()
assert len(RULE_BASE) == 27

# Grid titik defuzzifikasi: presisi tinggi di semesta 23–2.000 Juta (23 Jt - 2 Miliar)
Z = np.linspace(SEMESTA["harga"][0], SEMESTA["harga"][1], 1978)


# ---------------------------------------------------------------------------
# 4. Validasi input
# ---------------------------------------------------------------------------
def validasi_input(jarak, tanah, bangunan) -> tuple[float, float, float]:
    """Memeriksa input; mengembalikan tuple float atau melempar InputTidakValid."""
    nilai = {"jarak lokasi": jarak, "luas tanah": tanah, "luas bangunan": bangunan}
    bersih = {}
    for nama, v in nilai.items():
        if v is None or (isinstance(v, str) and v.strip() == ""):
            raise InputTidakValid(f"Input {nama} tidak boleh kosong.")
        if isinstance(v, bool):
            raise InputTidakValid(f"Input {nama} harus berupa angka.")
        try:
            f = float(str(v).replace(",", ".")) if isinstance(v, str) else float(v)
        except (TypeError, ValueError):
            raise InputTidakValid(f"Input {nama} harus berupa angka.") from None
        if math.isnan(f) or math.isinf(f):
            raise InputTidakValid(f"Input {nama} harus berupa angka yang terhingga.")
        bersih[nama] = f

    batas = {"jarak lokasi": ("lokasi", "km"), "luas tanah": ("tanah", "m²"),
             "luas bangunan": ("bangunan", "m²")}
    for nama, (kunci, satuan) in batas.items():
        lo, hi = SEMESTA[kunci]
        if bersih[nama] < lo:
            raise InputTidakValid(f"Input {nama} tidak boleh negatif (minimal {lo:g} {satuan}).")
        if bersih[nama] > hi:
            raise InputTidakValid(f"Input {nama} melebihi batas maksimum {hi:g} {satuan}.")
    return bersih["jarak lokasi"], bersih["luas tanah"], bersih["luas bangunan"]


# ---------------------------------------------------------------------------
# 5. Tahapan Mamdani
# ---------------------------------------------------------------------------
def fuzzifikasi(jarak: float, tanah: float, bangunan: float) -> dict:
    """Tahap 1: ubah nilai tegas menjadi derajat keanggotaan."""
    masukan = {"lokasi": jarak, "tanah": tanah, "bangunan": bangunan}
    return {var: {lab: float(derajat(var, lab, nilai)) for lab in FUNGSI_KEANGGOTAAN[var]}
            for var, nilai in masukan.items()}


def evaluasi_aturan(fuzz: dict) -> list[dict]:
    """Tahap 2: alpha-predikat tiap aturan = MIN dari ketiga derajat anteseden."""
    hasil = []
    for r in RULE_BASE:
        m1 = fuzz["lokasi"][r["lokasi"]]
        m2 = fuzz["tanah"][r["tanah"]]
        m3 = fuzz["bangunan"][r["bangunan"]]
        item = dict(r)
        item.update({"mu_lokasi": m1, "mu_tanah": m2, "mu_bangunan": m3,
                     "alpha": min(m1, m2, m3)})
        hasil.append(item)
    return hasil


def implikasi_agregasi(aturan_eval: list[dict]):
    """Tahap 3 & 4: implikasi MIN per aturan, agregasi MAX seluruh aturan.

    Mengembalikan (kurva_implikasi, kurva_agregat) dengan kurva_implikasi berupa
    dict {nomor_aturan: array} hanya untuk aturan aktif (alpha > 0).
    """
    kurva_impl = {}
    agregat = np.zeros_like(Z)
    for r in aturan_eval:
        if r["alpha"] > 0:
            potong = np.minimum(r["alpha"], derajat("harga", r["harga"], Z))
            kurva_impl[r["no"]] = potong
            agregat = np.maximum(agregat, potong)
    return kurva_impl, agregat


def defuzzifikasi_centroid(z, mu) -> float:
    """Tahap 5: z* = sum(z * mu) / sum(mu)."""
    penyebut = float(np.sum(mu))
    if penyebut <= 0:
        raise ValueError("Tidak ada aturan yang aktif; defuzzifikasi tidak dapat dilakukan.")
    return float(np.sum(z * mu) / penyebut)


def kategori_harga(harga_juta: float) -> tuple[str, dict]:
    """Kategori = himpunan harga dengan derajat keanggotaan tertinggi di nilai hasil."""
    derajat_kat = {lab: float(derajat("harga", lab, harga_juta)) for lab in URUTAN_HARGA}
    return max(derajat_kat, key=derajat_kat.get), derajat_kat


def format_rupiah(juta: float) -> str:
    """Mis. 1234.5 (juta) -> 'Rp 1.234.500.000'."""
    rupiah = int(round(juta * 1_000_000))
    return "Rp " + f"{rupiah:,}".replace(",", ".")


def hitung_harga(jarak, tanah, bangunan) -> dict:
    """Pipeline lengkap Mamdani. Melempar InputTidakValid bila input tidak valid."""
    jarak, tanah, bangunan = validasi_input(jarak, tanah, bangunan)
    fuzz = fuzzifikasi(jarak, tanah, bangunan)
    aturan = evaluasi_aturan(fuzz)
    kurva_impl, agregat = implikasi_agregasi(aturan)
    harga_juta = defuzzifikasi_centroid(Z, agregat)
    kategori, derajat_kat = kategori_harga(harga_juta)
    return {
        "input": {"jarak": jarak, "tanah": tanah, "bangunan": bangunan},
        "fuzzifikasi": fuzz,
        "aturan": aturan,
        "aturan_aktif": [r for r in aturan if r["alpha"] > 0],
        "kurva_implikasi": kurva_impl,
        "z": Z,
        "kurva_agregat": agregat,
        "harga_juta": harga_juta,
        "harga_rupiah": int(round(harga_juta * 1_000_000)),
        "harga_format": format_rupiah(harga_juta),
        "kategori": kategori,
        "derajat_kategori": derajat_kat,
    }


# ---------------------------------------------------------------------------
# 6. Dataset, evaluasi, dan riwayat
# ---------------------------------------------------------------------------
def prediksi_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Menambah kolom prediksi fuzzy (Rupiah) untuk setiap baris dataset."""
    hasil = df.copy()
    hasil["Harga_Prediksi_Fuzzy"] = [
        hitung_harga(r.Jarak_Pusat_Kota_km, r.Luas_Tanah_m2, r.Luas_Bangunan_m2)["harga_rupiah"]
        for r in hasil.itertuples()
    ]
    return hasil


def hitung_mae_rmse(aktual, prediksi) -> tuple[float, float]:
    """MAE = rata-rata |y - yhat| ; RMSE = akar rata-rata (y - yhat)^2."""
    a, p = np.asarray(aktual, float), np.asarray(prediksi, float)
    galat = a - p
    return float(np.mean(np.abs(galat))), float(np.sqrt(np.mean(galat ** 2)))


def evaluasi_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Melengkapi dataset dengan prediksi, selisih, dan persentase galat absolut."""
    hasil = prediksi_dataset(df)
    hasil["Selisih"] = hasil["Harga_Aktual"] - hasil["Harga_Prediksi_Fuzzy"]
    hasil["Galat_Absolut"] = hasil["Selisih"].abs()
    hasil["Galat_Persen"] = hasil["Galat_Absolut"] / hasil["Harga_Aktual"] * 100
    return hasil


def baca_dataset(path: str | Path | None = None) -> pd.DataFrame:
    """Membaca dataset.csv (default: di folder yang sama dengan file ini)."""
    path = Path(path) if path else Path(__file__).resolve().parent / "dataset.csv"
    if not path.exists():
        raise FileNotFoundError(f"File dataset tidak ditemukan: {path}")
    return pd.read_csv(path)


def baris_riwayat(hasil: dict, waktu: str) -> dict:
    """Satu baris riwayat perhitungan untuk tabel riwayat dan ekspor CSV."""
    i = hasil["input"]
    return {"Waktu": waktu, "Jarak (km)": i["jarak"], "Luas Tanah (m²)": i["tanah"],
            "Luas Bangunan (m²)": i["bangunan"], "Aturan Aktif": len(hasil["aturan_aktif"]),
            "Estimasi Harga (Rp)": hasil["harga_rupiah"], "Kategori": hasil["kategori"]}


def riwayat_ke_csv(riwayat: list[dict]) -> bytes:
    """Mengubah daftar riwayat menjadi byte CSV (untuk tombol unduh)."""
    if not riwayat:
        raise ValueError("Riwayat masih kosong; tidak ada data untuk diekspor.")
    return pd.DataFrame(riwayat).to_csv(index=False).encode("utf-8")