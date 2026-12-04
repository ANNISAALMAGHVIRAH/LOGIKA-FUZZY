"""
visualisasi.py
==============
Modul visualisasi grafik modern bertema Quiet Luxury & Warm Minimalist
untuk aplikasi web Sistem Penentuan Harga Rumah (Fuzzy Mamdani).
Menggunakan palet warna warm bronze, champagne gold, linen, dan espresso dark canvas.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from fuzzy_logic import FUNGSI_KEANGGOTAAN, NAMA_VARIABEL, SEMESTA, derajat

# Palet warna Warm Luxury & Earth Tones (No Blue)
PALET = {
    "lokasi": ["#dfc19a", "#c29b68", "#c25e5e"],            # Sangat Strategis (Champagne), Strategis (Bronze), Tidak Strategis (Terracotta)
    "tanah": ["#b58a58", "#dfc19a", "#8a9a86"],             # Kecil (Cognac), Sedang (Champagne), Luas (Muted Sage)
    "bangunan": ["#9a7b56", "#c5beb3", "#6e8b74"],          # Sempit (Warm Bronze), Sedang (Linen), Luas (Earth Green)
    "harga": ["#dfc19a", "#c29b68", "#a8a29e", "#c87d55", "#c25e5e"],  # Sangat Murah -> Sangat Mahal
}

DARK_BG = "#161412"
AXES_BG = "#1c1917"
BORDER_COLOR = "#38332e"
GRID_COLOR = "#2a2622"
TEXT_COLOR = "#f5f5f0"
MUTED_TEXT = "#a8a29e"


def _set_chart_style(ax, title, xlabel, ylabel):
    """Menerapkan gaya visual elegan warm dark mode pada sumbu grafik."""
    ax.set_title(title, fontsize=10.5, fontweight="bold", pad=10, color=TEXT_COLOR)
    ax.set_xlabel(xlabel, fontsize=8.5, color=MUTED_TEXT, labelpad=6)
    ax.set_ylabel(ylabel, fontsize=8.5, color=MUTED_TEXT, labelpad=8)
    ax.set_ylim(-0.04, 1.05)
    ax.grid(True, linestyle="--", alpha=0.4, color=GRID_COLOR)
    ax.tick_params(colors=MUTED_TEXT, labelsize=8)
    for spine in ax.spines.values():
        spine.set_color(BORDER_COLOR)
        spine.set_linewidth(1.0)


def plot_kurva_variabel(var: str):
    """Plot fungsi keanggotaan untuk satu variabel dengan tata letak lega tanpa tabrakan label."""
    fig, ax = plt.subplots(figsize=(6.2, 3.6), facecolor=DARK_BG)
    ax.set_facecolor(AXES_BG)
    lo, hi = SEMESTA[var]
    x = np.linspace(lo, hi, 500)
    warna_list = PALET.get(var, ["#dfc19a", "#c29b68", "#9a7b56"])

    for idx, label in enumerate(FUNGSI_KEANGGOTAAN[var]):
        c = warna_list[idx % len(warna_list)]
        y = np.array([derajat(var, label, xi) for xi in x])
        ax.plot(x, y, label=label, linewidth=2.2, color=c)
        ax.fill_between(x, 0, y, color=c, alpha=0.15)

    unit = "km" if var == "lokasi" else "m²" if var in ("tanah", "bangunan") else "Juta Rp"
    _set_chart_style(ax, NAMA_VARIABEL[var], f"Rentang Nilai ({unit})", "Derajat Keanggotaan (μ)")
    ax.legend(fontsize=8, loc="upper right", frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)
    fig.tight_layout(pad=1.2)
    return fig


def plot_fuzzifikasi_variabel(var: str, v: float):
    """Plot fungsi keanggotaan untuk satu variabel input dan tandai nilai v."""
    fig, ax = plt.subplots(figsize=(5.5, 3.2), facecolor=DARK_BG)
    ax.set_facecolor(AXES_BG)
    lo, hi = SEMESTA[var]
    x = np.linspace(lo, hi, 500)

    warna_list = PALET.get(var, ["#dfc19a", "#c29b68", "#9a7b56"])
    for idx, label in enumerate(FUNGSI_KEANGGOTAAN[var]):
        c = warna_list[idx % len(warna_list)]
        y = np.array([derajat(var, label, xi) for xi in x])
        ax.plot(x, y, label=label, linewidth=2.2, color=c)
        ax.fill_between(x, 0, y, color=c, alpha=0.12)

    mu_val = [derajat(var, l, v) for l in FUNGSI_KEANGGOTAAN[var]]
    max_mu = max(mu_val) if mu_val else 1.0
    ax.axvline(x=v, color="#e5a759", linestyle="--", linewidth=2.0,
               label=f"Input = {v:g} (μ maks={max_mu:.2f})")
    ax.scatter([v], [max_mu], color="#e5a759", s=45, zorder=5)

    _set_chart_style(ax, f"Fuzzifikasi: {NAMA_VARIABEL[var]}", "Nilai Input", "Derajat Keanggotaan (μ)")
    ax.legend(fontsize=8, loc="upper right", frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)
    fig.tight_layout()
    return fig


def plot_inferensi(hasil: dict):
    """Plot kurva implikasi tiap aturan aktif (kiri) dan agregasi + centroid (kanan)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.2), facecolor=DARK_BG)
    ax1.set_facecolor(AXES_BG)
    ax2.set_facecolor(AXES_BG)
    z = hasil["z"]

    # 1. Implikasi MIN tiap aturan aktif
    kurva_impl = hasil.get("kurva_implikasi", {})
    if kurva_impl:
        colors = plt.cm.copper(np.linspace(0.3, 0.95, len(kurva_impl)))
        for (no_aturan, kurva), c in zip(kurva_impl.items(), colors):
            ax1.plot(z, kurva, label=f"Rule #{no_aturan}", linewidth=2.0, color=c)
            ax1.fill_between(z, 0, kurva, color=c, alpha=0.15)
        ax1.legend(fontsize=8, loc="upper right", frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)
    _set_chart_style(ax1, "1. Implikasi MIN Tiap Aturan Aktif", "Harga (Juta Rp)", "Tingkat Potong (α-predikat)")

    # 2. Agregasi MAX dan centroid
    agregat = hasil.get("kurva_agregat", np.zeros_like(z))
    centroid = hasil["harga_juta"]
    ax2.plot(z, agregat, color="#dfc19a", linewidth=2.5, label="Kurva Agregasi (MAX)")
    ax2.fill_between(z, 0, agregat, color="#c29b68", alpha=0.35)
    ax2.axvline(x=centroid, color="#e5a759", linestyle="--", linewidth=2.2,
                label=f"Centroid = Rp {centroid:,.1f} Juta")
    ax2.scatter([centroid], [0], color="#e5a759", s=60, zorder=5, marker="^")
    _set_chart_style(ax2, "2. Agregasi MAX & Defuzzifikasi Centroid", "Harga (Juta Rp)", "Derajat Agregat (μ)")
    ax2.legend(fontsize=8.5, loc="upper right", frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)

    fig.tight_layout()
    return fig


def plot_fungsi_keanggotaan():
    """Plot fungsi keanggotaan seluruh variabel input dan output dalam 4 panel dengan jarak lega."""
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 9.0), facecolor=DARK_BG)
    daftar_var = ["lokasi", "tanah", "bangunan", "harga"]

    for ax, var in zip(axes.flatten(), daftar_var):
        ax.set_facecolor(AXES_BG)
        lo, hi = SEMESTA[var]
        x = np.linspace(lo, hi, 500)
        warna_list = PALET.get(var, ["#dfc19a", "#c29b68", "#9a7b56"])

        for idx, label in enumerate(FUNGSI_KEANGGOTAAN[var]):
            c = warna_list[idx % len(warna_list)]
            y = np.array([derajat(var, label, xi) for xi in x])
            ax.plot(x, y, label=label, linewidth=2.0, color=c)
            ax.fill_between(x, 0, y, color=c, alpha=0.12)

        unit = "km" if var == "lokasi" else "m²" if var in ("tanah", "bangunan") else "Juta Rp"
        _set_chart_style(ax, NAMA_VARIABEL[var], f"Rentang Nilai ({unit})", "Derajat Keanggotaan (μ)")
        ax.legend(fontsize=8, loc="upper right", frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)

    fig.subplots_adjust(left=0.08, right=0.96, top=0.92, bottom=0.08, wspace=0.28, hspace=0.45)
    return fig


def plot_perbandingan_harga(df: pd.DataFrame):
    """Plot perbandingan harga aktual vs prediksi fuzzy untuk data sampel."""
    fig, ax = plt.subplots(figsize=(11, 4.2), facecolor=DARK_BG)
    ax.set_facecolor(AXES_BG)
    x = np.arange(len(df))
    aktual = df["Harga_Aktual"] / 1e6
    prediksi = df["Harga_Prediksi_Fuzzy"] / 1e6

    ax.plot(x, aktual, marker="o", markersize=4.5, label="Harga Aktual (Simulasi)",
            color="#dfc19a", linewidth=2.0)
    ax.plot(x, prediksi, marker="s", markersize=4.5, label="Prediksi Fuzzy Mamdani",
            color="#c25e5e", linestyle="--", linewidth=2.0)
    ax.fill_between(x, aktual, prediksi, color="#9a7b56", alpha=0.25, label="Selisih (Error)")

    ax.set_title("Perbandingan Harga Aktual vs Prediksi Fuzzy (Juta Rp)", fontsize=11, fontweight="bold", pad=10, color=TEXT_COLOR)
    ax.set_xlabel("Indeks Sampel Rumah (RMH-001 s/d RMH-040)", fontsize=9, fontweight="600", color=MUTED_TEXT)
    ax.set_ylabel("Harga (Juta Rp)", fontsize=9, fontweight="600", color=MUTED_TEXT)
    ax.grid(True, linestyle="--", alpha=0.5, color=GRID_COLOR)
    ax.tick_params(colors=MUTED_TEXT, labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color(BORDER_COLOR)
    ax.legend(fontsize=9, frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)
    fig.tight_layout()
    return fig


def plot_evaluasi(df: pd.DataFrame):
    """Plot distribusi atau galat persentase prediksi."""
    fig, ax = plt.subplots(figsize=(11, 3.8), facecolor=DARK_BG)
    ax.set_facecolor(AXES_BG)
    x = np.arange(len(df))
    galat_persen = df["Galat_Persen"]
    mean_err = galat_persen.mean()

    # Warna bar gradient warm earth tones
    colors = ["#c29b68" if g <= mean_err else "#b58a58" if g <= 15 else "#c25e5e" for g in galat_persen]
    ax.bar(x, galat_persen, color=colors, alpha=0.85, edgecolor=BORDER_COLOR, linewidth=0.5, width=0.65)
    ax.axhline(mean_err, color="#dfc19a", linestyle="--", linewidth=1.8,
               label=f"Rata-rata Galat = {mean_err:.2f}%")

    ax.set_title("Persentase Galat Absolut Tiap Sampel (%)", fontsize=11, fontweight="bold", pad=10, color=TEXT_COLOR)
    ax.set_xlabel("Indeks Sampel Rumah", fontsize=9, fontweight="600", color=MUTED_TEXT)
    ax.set_ylabel("Galat (%)", fontsize=9, fontweight="600", color=MUTED_TEXT)
    ax.grid(True, linestyle="--", alpha=0.5, color=GRID_COLOR)
    ax.tick_params(colors=MUTED_TEXT, labelsize=8.5)
    for spine in ax.spines.values():
        spine.set_color(BORDER_COLOR)
    ax.legend(fontsize=9, frameon=True, facecolor=AXES_BG, edgecolor=BORDER_COLOR, labelcolor=TEXT_COLOR)
    fig.tight_layout()
    return fig
