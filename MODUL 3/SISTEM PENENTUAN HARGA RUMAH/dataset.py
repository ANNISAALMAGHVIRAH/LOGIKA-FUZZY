"""
buat_dataset.py - membuat dataset.csv (DATA SIMULASI, bukan transaksi nyata).

Harga aktual dibangkitkan dari rumus sederhana yang INDEPENDEN dari aturan fuzzy:
    harga(juta) = 1 + 0.03*luas_tanah + 0.06*luas_bangunan + 10*exp(-jarak/15)
ditambah derau acak multiplikatif (simpangan baku 7%), dibulatkan ke 0.5 juta terdekat
dan dibatasi pada rentang 1 - 23 juta. Seed tetap agar hasil dapat diulang.
"""
import numpy as np
import pandas as pd
from fuzzy_logic import prediksi_dataset

N, SEED = 40, 2026
rng = np.random.default_rng(SEED)
jarak    = np.round(rng.uniform(1, 48, N), 1)
tanah    = np.round(rng.uniform(36, 200, N)).astype(int)
bangunan = np.clip(np.round(tanah * rng.uniform(0.35, 0.80, N)), 21, 150).astype(int)

dasar = 23 + (tanah / 200.0) * 550 + (bangunan / 150.0) * 450 + 200 * np.exp(-jarak / 15.0)
juta  = np.clip(np.round(dasar * rng.normal(1.0, 0.05, N) / 5.0) * 5.0, 23, 2000)

df = pd.DataFrame({
    "ID":                   np.arange(1, N + 1),
    "Kode_Rumah":           [f"RMH-{i:03d}" for i in range(1, N + 1)],
    "Jarak_Pusat_Kota_km":  jarak,
    "Luas_Tanah_m2":        tanah,
    "Luas_Bangunan_m2":     bangunan,
    "Harga_Aktual":         (juta * 1_000_000).astype("int64"),
})
df = prediksi_dataset(df)
df.to_csv("dataset.csv", index=False)
print(df.head(), "\nJumlah data:", len(df))
