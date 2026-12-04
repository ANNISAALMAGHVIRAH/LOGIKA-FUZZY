"""
components.py
=============
Modul komponen antarmuka pengguna (UI), tema CSS Quiet Luxury & Warm Minimalist,
dan fungsi pendukung presentasi visual. Terinspirasi dari estetika arsitektur editorial
kontemporer (Vista) dengan dominasi warna espresso, warm bronze,
champagne gold, dan linen cream (tanpa warna biru).
"""

import base64
from pathlib import Path
import textwrap
import streamlit as st

VISTA_BG_PATH = Path(__file__).resolve().parent / "vista_house.jpg"
VISTA_CLEAN_PATH = Path(__file__).resolve().parent / "vista_house_clean.jpg"
BG_IMAGE_PATH = Path(__file__).resolve().parent / "sidebar_bg.jpg"
LOGO_IMAGE_PATH = Path(__file__).resolve().parent / "logo_new.png"
LOGO_PNG_PATH = Path(__file__).resolve().parent / "logo.png"


def get_vista_bg_base64() -> str:
    """Mengonversi file gambar background hero rumah (vista_house.jpg) ke string Base64."""
    for p in [VISTA_BG_PATH, VISTA_CLEAN_PATH, BG_IMAGE_PATH]:
        if p.exists():
            with open(p, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return ""


def get_sidebar_bg_base64() -> str:
    """Mengonversi file gambar background sidebar menjadi string Base64."""
    if BG_IMAGE_PATH.exists():
        with open(BG_IMAGE_PATH, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""


def get_logo_base64():
    """Mengonversi file logo (jpg/png) menjadi string Base64 dan tipe MIME."""
    base_dir = Path(__file__).resolve().parent
    for path in [base_dir / "logo_new.png", base_dir / "logo_new.jpg", base_dir / "logo.png"]:
        if path.exists():
            ext = path.suffix.lower().lstrip(".")
            mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
            with open(path, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8"), mime
    return "", "png"


def terbilang(n: int) -> str:
    """Mengubah nominal angka menjadi kalimat terbilang bahasa Indonesia."""
    satuan = ["", "Satu", "Dua", "Tiga", "Empat", "Lima", "Enam", "Tujuh", "Delapan", "Sembilan", "Sepuluh", "Sebelas"]
    n = int(round(n))
    if n < 12:
        return satuan[n]
    elif n < 20:
        return terbilang(n - 10) + " Belas"
    elif n < 100:
        return terbilang(n // 10) + " Puluh" + (" " + terbilang(n % 10) if n % 10 != 0 else "")
    elif n < 200:
        return "Seratus" + (" " + terbilang(n - 100) if n - 100 != 0 else "")
    elif n < 1000:
        return terbilang(n // 100) + " Ratus" + (" " + terbilang(n % 100) if n % 100 != 0 else "")
    elif n < 2000:
        return "Seribu" + (" " + terbilang(n - 1000) if n - 1000 != 0 else "")
    elif n < 1000000:
        return terbilang(n // 1000) + " Ribu" + (" " + terbilang(n % 1000) if n % 1000 != 0 else "")
    elif n < 1000000000:
        return terbilang(n // 1000000) + " Juta" + (" " + terbilang(n % 1000000) if n % 1000000 != 0 else "")
    elif n < 1000000000000:
        return terbilang(n // 1000000000) + " Miliar" + (" " + terbilang(n % 1000000000) if n % 1000000000 != 0 else "")
    else:
        return terbilang(n // 1000000000000) + " Triliun" + (" " + terbilang(n % 1000000000000) if n % 1000000000000 != 0 else "")


CSS_STYLING = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500;1,600;1,700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">

<style>
/* Reset dasar & tipografi editorial */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    color: #f5f5f0;
}

.stApp {
    background-color: #12110f !important;
}

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 3.5rem;
    max-width: 100% !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Inner content wrapper for content grids */
.content-wrap {
    max-width: 1240px;
    margin: 0 auto;
    padding: 0 0.5rem;
}

/* ======================================================
   VISTA-STYLE FULL BLEED HERO SECTION
   ====================================================== */
.vista-hero {
    position: relative;
    width: 100%;
    min-height: 88vh;
    border-radius: 20px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    margin-top: -66px !important;
    margin-bottom: 2.2rem;
    box-shadow: 0 25px 60px rgba(0, 0, 0, 0.8);
    border: 1px solid rgba(194, 155, 104, 0.22);
    z-index: 1;
}
.vista-hero-bg {
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center center;
    background-repeat: no-repeat;
    z-index: 0;
}
.vista-hero-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        to right,
        rgba(18, 17, 15, 0.92) 0%,
        rgba(18, 17, 15, 0.75) 45%,
        rgba(18, 17, 15, 0.25) 100%
    );
    z-index: 1;
}
.vista-hero-body {
    position: relative;
    z-index: 2;
    padding: 6.5rem 3.5rem 3rem 3.5rem;
    max-width: 680px;
    margin: auto 0;
    text-align: left;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    flex: 1;
}
@media (max-width: 768px) {
    .vista-hero-body {
        padding: 5rem 1.8rem 2.5rem 1.8rem;
    }
}
.vista-hero-title {
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: clamp(3rem, 5.5vw, 4.8rem);
    font-weight: 700 !important;
    line-height: 1.08;
    color: #ffffff;
    letter-spacing: -0.015em;
    margin: 0 0 1rem 0;
    text-align: left;
    text-shadow: 0 4px 25px rgba(0, 0, 0, 0.75);
}
.vista-hero-title .gold-serif {
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    color: #dfc19a;
    font-style: italic;
    font-weight: 700 !important;
}
.vista-hero-subtitle {
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    font-size: clamp(0.78rem, 0.95vw, 0.88rem);
    font-weight: 600 !important;
    letter-spacing: 0.24em !important;
    text-transform: uppercase !important;
    color: rgba(245, 245, 240, 0.82) !important;
    margin: 0 0 2.2rem 0;
    text-align: left;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.7);
    line-height: 1.65;
}
.vista-hero-desc {
    display: none !important;
}
.vista-hero-actions {
    display: flex;
    align-items: center;
    justify-content: flex-start;
    gap: 1.2rem;
    margin: 0;
}
.vista-btn-primary {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: #c29b68;
    color: #12110f !important;
    border: none;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.62rem 1.6rem;
    border-radius: 4px;
    text-decoration: none !important;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
    transition: all 0.22s ease;
    cursor: pointer;
}
.vista-btn-primary:hover {
    background: #dfc19a;
    color: #12110f !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(194, 155, 104, 0.4);
}
.vista-hero-footer {
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    justify-content: space-around;
    flex-wrap: wrap;
    gap: 1.5rem;
    padding: 1.6rem 3rem 1.8rem 3rem;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    background: rgba(18, 17, 15, 0.45);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
}
.vista-bottom-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    color: #f5f5f0;
}
.vista-bottom-stars {
    color: #dfc19a;
    font-size: 1.15rem;
    letter-spacing: 0.08em;
}
.vista-bottom-rate {
    font-size: 1.35rem;
    font-weight: 700;
    color: #ffffff;
}
.vista-bottom-icon {
    font-size: 1.4rem;
    color: #dfc19a;
}
.vista-bottom-text {
    font-size: 0.95rem;
    font-weight: 600;
    color: #f5f5f0;
    line-height: 1.25;
}
.vista-bottom-sub {
    font-size: 0.73rem;
    color: rgba(245, 245, 240, 0.65);
    display: block;
}
.vista-bottom-divider {
    width: 1px;
    height: 32px;
    background: rgba(255, 255, 255, 0.14);
}

/* ======================================================
   HERO BANNER (Halaman Selain Dashboard)
   ====================================================== */
.hero-banner {
    background: linear-gradient(145deg, #181614 0%, #221e1a 50%, #151310 100%);
    border: 1px solid rgba(194, 155, 104, 0.28);
    color: #f5f5f0;
    margin-top: -66px !important;
    padding: 6.2rem 2.6rem 2.2rem 2.6rem;
    border-radius: 16px;
    margin-bottom: 1.8rem;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65), 0 0 45px rgba(194, 155, 104, 0.06);
    position: relative;
    overflow: hidden;
    z-index: 1;
}
.hero-banner::before {
    content: '';
    position: absolute;
    top: -80px; right: -80px;
    width: 280px; height: 280px;
    background: radial-gradient(circle, rgba(194, 155, 104, 0.16) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-banner::after {
    content: '';
    position: absolute;
    bottom: -60px; left: 20%;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(154, 123, 86, 0.12) 0%, transparent 65%);
    border-radius: 50%;
}
.hero-badge-row {
    display: flex;
    gap: 0.65rem;
    flex-wrap: wrap;
    margin-bottom: 0.9rem;
    position: relative; z-index: 1;
}
.hero-tag {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.25rem 0.85rem;
    border-radius: 999px;
    background: rgba(194, 155, 104, 0.12);
    color: #dfc19a;
    border: 1px solid rgba(194, 155, 104, 0.32);
}
.hero-banner h1 {
    font-family: 'Cormorant Garamond', Georgia, serif;
    color: #f5f5f0 !important;
    margin: 0;
    font-size: 2.5rem;
    font-weight: 600;
    letter-spacing: -0.01em;
    line-height: 1.15;
    position: relative; z-index: 1;
}
.hero-banner p {
    margin: 0.6rem 0 0 0;
    color: #c5beb3 !important;
    font-size: 0.96rem;
    line-height: 1.6;
    max-width: 820px;
    position: relative; z-index: 1;
}

/* ======================================================
   METRIC CARDS — Warm Espresso with Bronze Top Line
   ====================================================== */
div[data-testid="stMetric"] {
    background: #1a1815 !important;
    padding: 1.25rem 1.4rem !important;
    border-radius: 12px !important;
    border: 1px solid rgba(194, 155, 104, 0.2) !important;
    border-top: 2px solid #c29b68 !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45) !important;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.65), 0 0 20px rgba(194, 155, 104, 0.1) !important;
    border-color: rgba(223, 193, 154, 0.35) !important;
}
div[data-testid="stMetric"] [data-testid="stMetricLabel"] p {
    color: #b58a58 !important;
    font-size: 0.74rem !important;
    font-weight: 700 !important;
    text-transform: uppercase;
    letter-spacing: 0.12em;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] div {
    color: #f5f5f0 !important;
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    font-size: 1.95rem !important;
    font-weight: 600 !important;
}

/* ======================================================
   INFO/GUIDE CARD
   ====================================================== */
.card-box {
    background: #181614;
    color: #f5f5f0 !important;
    border-radius: 14px;
    padding: 1.6rem 1.8rem;
    border: 1px solid rgba(194, 155, 104, 0.2);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45);
    margin: 0.6rem 0 1.6rem 0;
}
.section-title, h3, div[data-testid="stMarkdownContainer"] h3, .card-box h3 {
    font-family: 'Cormorant Garamond', Georgia, serif !important;
    margin: 1.6rem 0 0.85rem 0 !important;
    font-size: 1.45rem !important;
    font-weight: 600 !important;
    color: #c5beb3 !important;
    letter-spacing: 0.02em !important;
    line-height: 1.2 !important;
    text-align: left !important;
    padding: 0 !important;
}
.card-box * {
    color: #c5beb3;
}

/* ======================================================
   STEP GRID
   ====================================================== */
.step-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1.1rem;
    margin-top: 0.6rem;
}
.step-item {
    background: #1f1c19;
    border: 1px solid rgba(194, 155, 104, 0.18);
    border-radius: 10px;
    padding: 1.25rem 1.2rem;
    border-left: 3px solid #c29b68;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.step-item:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.55);
    border-color: rgba(223, 193, 154, 0.35);
}
.step-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    background: #c29b68;
    color: #12110f !important;
    border-radius: 50%;
    font-weight: 800;
    font-size: 0.8rem;
    margin-bottom: 0.65rem;
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.step-title {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-weight: 600;
    font-size: 1.15rem;
    color: #f5f5f0 !important;
    margin-bottom: 0.35rem;
}
.step-desc {
    font-size: 0.84rem;
    color: #a8a29e !important;
    line-height: 1.55;
    margin: 0;
}

/* ======================================================
   VARIABLE PARAMETER CARDS
   ====================================================== */
.var-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 1.1rem;
    margin-top: 0.6rem;
    align-items: stretch;
}
@media (max-width: 1024px) {
    .var-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }
}
@media (max-width: 600px) {
    .var-grid {
        grid-template-columns: 1fr;
    }
}
.var-card {
    background: #1f1c19;
    border: 1px solid rgba(194, 155, 104, 0.18);
    border-radius: 10px;
    padding: 1.15rem 1rem;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.45);
    height: 100%;
    min-height: 105px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    border-top: 2px solid #9a7b56;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.var-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.6);
    border-color: rgba(223, 193, 154, 0.35);
}
.var-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.85rem;
}
.var-name {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-weight: 600;
    font-size: 1.25rem;
    color: #f5f5f0;
}
.var-range {
    background: rgba(194, 155, 104, 0.12);
    color: #dfc19a;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    padding: 0.22rem 0.6rem;
    border-radius: 6px;
    border: 1px solid rgba(194, 155, 104, 0.25);
}
.var-pills {
    display: flex;
    flex-wrap: nowrap;
    align-items: center;
    gap: 0.25rem;
    overflow-x: auto;
    scrollbar-width: none;
}
.var-pills::-webkit-scrollbar {
    display: none;
}
.pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    white-space: nowrap;
    padding: 0.18rem 0.38rem;
    border-radius: 999px;
    font-size: 0.67rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    background: #23201c;
    border: 1px solid rgba(194, 155, 104, 0.2);
    flex-shrink: 0;
}

/* ======================================================
   VALUATION RESULT CARD
   ====================================================== */
.valuation-card {
    background: linear-gradient(145deg, #191714 0%, #24201a 50%, #151310 100%);
    border: 1px solid rgba(194, 155, 104, 0.35);
    color: #f5f5f0;
    border-radius: 16px;
    padding: 2.2rem 2.6rem;
    margin-bottom: 1.8rem;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.75), 0 0 35px rgba(194, 155, 104, 0.08);
    position: relative;
    overflow: hidden;
}
.valuation-card::before {
    content: '';
    position: absolute;
    bottom: -80px; right: -80px;
    width: 280px; height: 280px;
    background: radial-gradient(circle, rgba(194, 155, 104, 0.15) 0%, transparent 65%);
    border-radius: 50%;
}
.valuation-card::after {
    content: '';
    position: absolute;
    top: -60px; left: -40px;
    width: 200px; height: 200px;
    background: radial-gradient(circle, rgba(154, 123, 86, 0.1) 0%, transparent 65%);
    border-radius: 50%;
}
.valuation-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 1.2rem;
    border-bottom: 1px solid rgba(194, 155, 104, 0.22);
    padding-bottom: 1.6rem;
    margin-bottom: 1.4rem;
    position: relative; z-index: 1;
}
.val-title-sub {
    font-size: 0.72rem;
    font-weight: 700;
    color: #b58a58;
    text-transform: uppercase;
    letter-spacing: 0.14em;
}
.val-price {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 3.2rem;
    font-weight: 600;
    color: #dfc19a;
    letter-spacing: -0.015em;
    line-height: 1.05;
    margin: 0.4rem 0 0.4rem 0;
}
.val-terbilang {
    font-family: 'Cormorant Garamond', Georgia, serif;
    font-size: 1.05rem;
    color: #c5beb3;
    font-style: italic;
    letter-spacing: 0.02em;
}
.badge-kat {
    display: inline-block;
    padding: 0.45rem 1.2rem;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    box-shadow: 0 4px 14px rgba(0,0,0,0.4);
}
.kat-sangat-murah { background: #23201a; color: #dfc19a; border: 1px solid #c29b68; }
.kat-murah        { background: #25221c; color: #e2d5c3; border: 1px solid #9a7b56; }
.kat-normal       { background: #28241e; color: #f5f5f0; border: 1px solid #b58a58; }
.kat-mahal        { background: #332718; color: #f5c78e; border: 1px solid #c88937; }
.kat-sangat-mahal { background: #381c1c; color: #fca5a5; border: 1px solid #c25e5e; }

.val-specs-row {
    display: flex;
    gap: 2rem;
    flex-wrap: wrap;
    font-size: 0.86rem;
    color: #c5beb3;
    position: relative; z-index: 1;
}
.val-spec-item b {
    color: #f5f5f0;
}

/* ======================================================
   BUTTONS
   ====================================================== */
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #a88352 0%, #c29b68 50%, #9a7b56 100%) !important;
    color: #12110f !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.06em !important;
    text-transform: uppercase !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.75rem 1.8rem !important;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45) !important;
    transition: all 0.22s ease !important;
}
div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 28px rgba(194, 155, 104, 0.35) !important;
    filter: brightness(1.08) !important;
}

div.stButton > button:not([kind="primary"]) {
    background: #1f1c19 !important;
    border: 1px solid rgba(194, 155, 104, 0.25) !important;
    color: #f5f5f0 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
div.stButton > button:not([kind="primary"]):hover {
    border-color: #c29b68 !important;
    color: #dfc19a !important;
}

/* ============================================================ */
/* SIDEBAR — DISEMBUNYIKAN TOTAL (FULL SCREEN LANDING EXPERIENCE) */
/* ============================================================ */
[data-testid="stSidebar"],
section[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
button[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
    width: 0 !important;
    visibility: hidden !important;
}

/* ============================================================ */
/* TOP HORIZONTAL NAVBAR MENU — FLOATING OVERLAY DI ATAS GAMBAR */
/* ============================================================ */
div[data-testid="stHorizontalBlock"]:has(div[data-testid="stRadio"]) {
    position: relative !important;
    z-index: 100 !important;
    padding: 0.8rem 1.8rem 0.2rem 1.8rem !important;
    background: transparent !important;
    pointer-events: auto !important;
}

div[data-testid="stRadio"] > label,
div[data-testid="stRadio"] label[data-testid="stWidgetLabel"],
div[data-testid="stRadio"] [data-testid="stWidgetLabel"] {
    display: none !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    visibility: hidden !important;
}

div[data-testid="stRadio"] {
    padding-top: 0 !important;
    margin-bottom: 0 !important;
    width: 100% !important;
    pointer-events: auto !important;
}

div[data-testid="stRadio"] div[role="radiogroup"],
div[data-testid="stRadio"] [data-testid="stRadioGroup"] {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: center !important;
    justify-content: flex-end !important;
    gap: 0.6rem !important;
    padding-right: 0.5rem !important;
    background: transparent !important;
    border: none !important;
    width: 100% !important;
    pointer-events: auto !important;
}

/* Pastikan kontainer menu SELALU tampil terlihat dengan jelas */
div[data-testid="stRadio"],
div[data-testid="stRadio"] [data-testid="stRadioOption"],
div[data-testid="stRadio"] [class*="ex50key0"],
div[data-testid="stRadio"] [class*="ex50key1"],
div[data-testid="stRadio"] [class*="ex50key2"],
div[data-testid="stRadio"] [class*="ex50key3"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
}

/* Sembunyikan lingkaran/titik radio Streamlit tanpa merusak event klik */
div[data-testid="stRadio"] input[type="radio"] {
    opacity: 0 !important;
    position: absolute !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    pointer-events: none !important;
}

div[data-testid="stRadio"] [class*="ex50key4"],
div[data-testid="stRadio"] [class*="ex50key5"],
div[data-testid="stRadio"] label svg {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
    opacity: 0 !important;
    border: none !important;
}

/* Link Navigasi Bersih Minimalis Satu Baris (No Wrap) */
div[data-testid="stRadio"] [data-testid="stRadioOption"],
div[data-testid="stRadio"] div[role="radiogroup"] label {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0.4rem 0.85rem !important;
    margin: 0 !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    border-radius: 999px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    flex-shrink: 0 !important;
    white-space: nowrap !important;
    transition: all 0.2s ease-in-out !important;
}

/* Teks tombol menu — selalu terlihat jelas dan kontras tinggi */
div[data-testid="stRadio"] [data-testid="stRadioOption"] *,
div[data-testid="stRadio"] div[role="radiogroup"] label * {
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: rgba(245, 245, 240, 0.82) !important;
    margin: 0 !important;
    line-height: 1.25 !important;
    white-space: nowrap !important;
    visibility: visible !important;
    opacity: 1 !important;
    transition: color 0.18s ease !important;
}

/* Efek hover kursor */
div[data-testid="stRadio"] [data-testid="stRadioOption"]:hover,
div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: rgba(255, 255, 255, 0.08) !important;
}
div[data-testid="stRadio"] [data-testid="stRadioOption"]:hover *,
div[data-testid="stRadio"] div[role="radiogroup"] label:hover * {
    color: #ffffff !important;
}

/* Navigasi Aktif / Terpilih — Kapsul halus glassmorphism */
div[data-testid="stRadio"] [data-testid="stRadioOption"]:has(input:checked),
div[data-testid="stRadio"] [data-testid="stRadioOption"][data-checked="true"],
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked),
div[data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] {
    background: rgba(255, 255, 255, 0.15) !important;
    border: 1px solid rgba(255, 255, 255, 0.28) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
}
div[data-testid="stRadio"] [data-testid="stRadioOption"]:has(input:checked) *,
div[data-testid="stRadio"] [data-testid="stRadioOption"][data-checked="true"] *,
div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) *,
div[data-testid="stRadio"] div[role="radiogroup"] label[data-checked="true"] * {
    color: #ffffff !important;
    font-weight: 700 !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
}

/* Tombol Sign-in / Simulasi di ujung kanan navbar */
.nav-signin-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 0.42rem 1.25rem;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.38);
    background: rgba(255, 255, 255, 0.04);
    color: #ffffff;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    transition: all 0.2s ease;
    cursor: pointer;
    white-space: nowrap;
}
.nav-signin-pill:hover {
    background: #ffffff;
    color: #12110f;
    border-color: #ffffff;
    transform: translateY(-1px);
    box-shadow: 0 4px 14px rgba(255, 255, 255, 0.2);
}

/* Penyesuaian khusus jika menu dibuka di Sidebar */
[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 0.5rem !important;
}
[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label {
    width: 100% !important;
    justify-content: flex-start !important;
    padding: 0.5rem 0.8rem !important;
    border-radius: 8px !important;
    background: rgba(26, 24, 21, 0.72) !important;
    border: 1px solid rgba(194, 155, 104, 0.22) !important;
}
[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(135deg, #a88352 0%, #c29b68 55%, #dfc19a 100%) !important;
    border-color: #dfc19a !important;
}
[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) * {
    color: #12110f !important;
}

/* ============================================================ */
/* STREAMLIT CONTROLS                                           */
/* ============================================================ */
button[data-baseweb="tab"] {
    font-weight: 600 !important;
    color: #a8a29e !important;
    border-radius: 6px 6px 0 0 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #dfc19a !important;
    border-bottom: 2px solid #c29b68 !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: #c29b68 !important;
}
div[data-baseweb="slider"] div[role="slider"] {
    background-color: #c29b68 !important;
    border-color: #dfc19a !important;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.5) !important;
}
div[data-baseweb="slider"] div[data-testid="stThumbValue"] {
    color: #dfc19a !important;
    font-weight: 700 !important;
}
div[data-baseweb="select"] > div {
    background-color: #1a1815 !important;
    border: 1px solid rgba(194, 155, 104, 0.25) !important;
    border-radius: 8px !important;
    color: #f5f5f0 !important;
    min-height: 42px !important;
    transition: all 0.2s ease !important;
}
div[data-baseweb="select"] > div:hover {
    border-color: #c29b68 !important;
}
div[data-baseweb="select"] svg {
    fill: #dfc19a !important;
    color: #dfc19a !important;
}
div[data-baseweb="select"] div[class*="placeholder"],
div[data-baseweb="select"] span[class*="placeholder"] {
    color: #f5f5f0 !important;
    font-weight: 600 !important;
    opacity: 0.95 !important;
}
div[data-testid="stNumberInput"] input {
    background-color: #1a1815 !important;
    color: #f5f5f0 !important;
    border-color: rgba(194, 155, 104, 0.25) !important;
}
div[data-testid="stAlert"] {
    background: #181614 !important;
    border: 1px solid rgba(194, 155, 104, 0.25) !important;
    border-radius: 10px !important;
    color: #f5f5f0 !important;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4) !important;
}
div[data-testid="stAlert"] p {
    color: #c5beb3 !important;
}
[data-testid="stDataFrame"] {
    border: 1px solid rgba(194, 155, 104, 0.2) !important;
    border-radius: 10px !important;
    overflow: hidden !important;
}
a {
    color: #dfc19a !important;
    text-decoration: none !important;
}
a:hover {
    color: #f5f5f0 !important;
    text-decoration: underline !important;
}
</style>
"""


def muat_css():
    """Menyematkan CSS global ke halaman Streamlit."""
    bg_b64 = get_sidebar_bg_base64()
    if bg_b64:
        data_uri = f"data:image/jpeg;base64,{bg_b64}"
        css = CSS_STYLING.replace("__SIDEBAR_BG_DATA_URI__", data_uri)
    else:
        css = CSS_STYLING.replace("url('__SIDEBAR_BG_DATA_URI__')", "none")
    st.markdown(css, unsafe_allow_html=True)


def render_sidebar_header():
    """Menampilkan header profil aplikasi di sidebar dengan tema Warm Luxury."""
    logo_b64, logo_mime = get_logo_base64()
    if logo_b64:
        img_html = f'<img src="data:image/{logo_mime};base64,{logo_b64}" style="width: 100px; height: auto; filter: drop-shadow(0 8px 18px rgba(0, 0, 0, 0.6)); margin-bottom: 0.35rem;" alt="Logo Rumah">'
    else:
        img_html = '<div style="display:inline-flex; align-items:center; justify-content:center; width:46px; height:46px; background:linear-gradient(135deg, rgba(194,155,104,0.35), rgba(154,123,86,0.2)); border-radius:12px; border:1px solid rgba(194,155,104,0.45); box-shadow:0 6px 20px rgba(0,0,0,0.5); margin-bottom:0.45rem;"><span style="font-size:1.6rem;">🏛️</span></div>'

    html = f"""
    <div style="text-align: center; padding: 0.95rem 0.6rem 1.05rem 0.6rem; background: rgba(24, 22, 19, 0.75); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); border-radius: 12px; border: 1px solid rgba(194, 155, 104, 0.25); margin-bottom: 0.6rem; position: relative; overflow: hidden; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.45);">
        <div style="position: absolute; top: -30px; right: -20px; width: 90px; height: 90px; background: radial-gradient(circle, rgba(194, 155, 104, 0.16) 0%, transparent 70%); border-radius: 50%;"></div>
        <div style="display: flex; align-items: center; justify-content: center;">{img_html}</div>
        <h2 style="font-family: 'Cormorant Garamond', Georgia, serif; margin: 0; font-size: 1.3rem; font-weight: 600; color: #f5f5f0; letter-spacing: 0.02em;">Penentuan Harga Rumah</h2>
        <div style="display: inline-block; margin-top: 0.35rem; padding: 0.2rem 0.75rem; border-radius: 999px; background: rgba(194, 155, 104, 0.12); border: 1px solid rgba(194, 155, 104, 0.3); font-size: 0.65rem; font-weight: 700; color: #dfc19a; letter-spacing: 0.14em; text-transform: uppercase;">Metode Fuzzy Mamdani</div>
    </div>
    <div style="font-size: 0.68rem; font-weight: 700; color: #b58a58; text-transform: uppercase; letter-spacing: 0.14em; margin: 0.5rem 0 0.35rem 0.25rem;">Navigasi Halaman</div>
    """
    st.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)


def render_top_navbar(halaman_dict: dict) -> str:
    """
    Menampilkan Top Navbar horizontal bergaya editorial luxury floating di atas hero:
    - Kiri: Logo golden house art-deco
    - Kanan: Menu navigasi radio Streamlit interaktif (dapat diklik langsung)
    """
    if "nav_halaman" not in st.session_state:
        st.session_state["nav_halaman"] = "Dashboard"

    logo_b64, logo_mime = get_logo_base64()
    if logo_b64:
        logo_html = f'''
        <div style="display: flex; align-items: center; gap: 0.8rem; height: 100%; padding-left: 0.2rem;">
            <img src="data:image/{logo_mime};base64,{logo_b64}" 
                 style="height: 40px; width: auto; object-fit: contain; filter: drop-shadow(0 2px 8px rgba(0,0,0,0.85));" 
                 alt="Logo Carly Home Estimation">
            <div style="display: flex; flex-direction: column; justify-content: center;">
                <span style="font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.35rem; font-weight: 700; color: #ffffff; letter-spacing: 0.18em; text-transform: uppercase; line-height: 1.05;">CARLY</span>
                <span style="font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.6rem; font-weight: 600; color: rgba(245, 245, 240, 0.82); letter-spacing: 0.24em; text-transform: uppercase; margin-top: 0.25rem;">HOME ESTIMATION</span>
            </div>
        </div>
        '''
    else:
        logo_html = '''
        <div style="display: flex; align-items: center; gap: 0.7rem;">
            <span style="font-size: 1.5rem; color: #dfc19a;">🏛️</span>
            <div style="display: flex; flex-direction: column; justify-content: center;">
                <span style="font-family: 'Cormorant Garamond', Georgia, serif; font-size: 1.35rem; font-weight: 700; color: #ffffff; letter-spacing: 0.18em; text-transform: uppercase; line-height: 1.05;">CARLY</span>
                <span style="font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.6rem; font-weight: 600; color: rgba(245, 245, 240, 0.82); letter-spacing: 0.24em; text-transform: uppercase; margin-top: 0.25rem;">HOME ESTIMATION</span>
            </div>
        </div>
        '''

    col_logo, col_space, col_nav = st.columns([2.5, 3.8, 1.7], vertical_alignment="center")
    with col_logo:
        st.markdown(textwrap.dedent(logo_html).strip(), unsafe_allow_html=True)

    with col_nav:
        pilihan = st.radio(
            "top_navigation_selector",
            options=list(halaman_dict.keys()),
            horizontal=True,
            label_visibility="collapsed",
            key="nav_halaman"
        )

    return pilihan


def render_vista_hero(total_riwayat: int = 0):
    """
    Menampilkan full-bleed Vista hero banner dengan background foto rumah arsitektur modern (vista_house.jpg),
    teks judul, deskripsi, tombol CTA 'Get Started >', serta bar 4 parameter statistik di bagian bawah:
    1. Variabel Input (3 Parameter)
    2. Kategori Harga (5 Himpunan)
    3. Basis Aturan (27 Aturan)
    4. Riwayat SQLite (Tersimpan)
    """
    bg_b64 = get_vista_bg_base64()
    if bg_b64:
        bg_style = f"background-image: url('data:image/jpeg;base64,{bg_b64}');"
    else:
        bg_style = "background-color: #1a1815;"

    tersimpan_str = f"{total_riwayat} Tersimpan"

    hero_html = f"""
    <div class="vista-hero">
        <div class="vista-hero-bg" style="{bg_style}"></div>
        <div class="vista-hero-overlay"></div>
        <div class="vista-hero-body">
            <h1 class="vista-hero-title" style="font-family: 'Cormorant Garamond', Georgia, serif !important; font-weight: 700 !important;">
                Sistem Penentuan<br>
                <span class="gold-serif" style="font-family: 'Cormorant Garamond', Georgia, serif !important; font-weight: 700 !important;">Harga Rumah</span>
            </h1>
            <div class="vista-hero-subtitle" style="font-family: 'Plus Jakarta Sans', sans-serif !important; font-weight: 600 !important; letter-spacing: 0.24em !important; text-transform: uppercase !important; color: rgba(245, 245, 240, 0.82) !important; font-size: clamp(0.78rem, 0.95vw, 0.88rem);">
                Berbasis Logika Fuzzy Mamdani
            </div>
            <div class="vista-hero-actions">
                <a href="?nav=Hitung+Estimasi" target="_self" class="vista-btn-primary">Get Started &rarr;</a>
            </div>
        </div>
        <div class="vista-hero-footer">
            <div class="vista-bottom-item">
                <div>
                    <span class="vista-bottom-sub" style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: #b58a58; display: block; margin-bottom: 0.25rem;">Variabel Input</span>
                    <span class="vista-bottom-text" style="font-size: 1.35rem; font-weight: 700; color: #ffffff;">3 Parameter</span>
                </div>
            </div>
            <div class="vista-bottom-divider"></div>
            <div class="vista-bottom-item">
                <div>
                    <span class="vista-bottom-sub" style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: #b58a58; display: block; margin-bottom: 0.25rem;">Kategori Harga</span>
                    <span class="vista-bottom-text" style="font-size: 1.35rem; font-weight: 700; color: #ffffff;">5 Himpunan</span>
                </div>
            </div>
            <div class="vista-bottom-divider"></div>
            <div class="vista-bottom-item">
                <div>
                    <span class="vista-bottom-sub" style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: #b58a58; display: block; margin-bottom: 0.25rem;">Basis Aturan</span>
                    <span class="vista-bottom-text" style="font-size: 1.35rem; font-weight: 700; color: #ffffff;">27 Aturan</span>
                </div>
            </div>
            <div class="vista-bottom-divider"></div>
            <div class="vista-bottom-item">
                <div>
                    <span class="vista-bottom-sub" style="font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.12em; color: #b58a58; display: block; margin-bottom: 0.25rem;">Riwayat</span>
                    <span class="vista-bottom-text" style="font-size: 1.35rem; font-weight: 700; color: #ffffff;">{tersimpan_str}</span>
                </div>
            </div>
        </div>
    </div>
    """
    st.markdown(textwrap.dedent(hero_html).strip(), unsafe_allow_html=True)


def render_hero(teks: str, sub: str = "", tag: str = ""):
    """Menampilkan hero header visual bernuansa quiet luxury editorial untuk halaman selain dashboard."""
    badges = []
    if tag and tag != "ESTETIKA PRESISI":
        badges.append(f'<span class="hero-tag">{tag}</span>')
    badges.append('<span class="hero-tag">FUZZY MAMDANI</span>')
    badge_html = "".join(badges)
    sub_html = f"<p>{sub}</p>" if sub else ""
    html = f'<div class="hero-banner"><div class="hero-badge-row">{badge_html}</div><h1>{teks}</h1>{sub_html}</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_panduan():
    """Menampilkan panduan 4 langkah penggunaan sistem bergaya arsitektural."""
    html = """
    <h3 class="section-title">Alur Penggunaan Sistem</h3>
    <div class="card-box" style="margin-top: 0.6rem;">
        <div class="step-grid">
            <div class="step-item">
                <div class="step-badge">1</div>
                <div class="step-title">Tentukan Spesifikasi</div>
                <p class="step-desc">Pilih preset cepat atau masukkan jarak lokasi (km), luas tanah (m²), dan luas bangunan (m²).</p>
            </div>
            <div class="step-item">
                <div class="step-badge">2</div>
                <div class="step-title">Perhitungan Mamdani</div>
                <p class="step-desc">Sistem menghitung derajat keanggotaan (μ), memotong konsekuen (MIN), dan menggabungkan kurva (MAX).</p>
            </div>
            <div class="step-item">
                <div class="step-badge">3</div>
                <div class="step-title">Defuzzifikasi Centroid</div>
                <p class="step-desc">Titik berat kurva agregat dihitung untuk menghasilkan nilai rupiah tegas (crisp value).</p>
            </div>
            <div class="step-item">
                <div class="step-badge">4</div>
                <div class="step-title">Pencatatan Database</div>
                <p class="step-desc">Hasil estimasi otomatis tersimpan ke SQLite dan dapat diekspor ke Excel (.xlsx) kapan saja.</p>
            </div>
        </div>
    </div>
    """
    st.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)


def render_parameter_cards():
    """Menampilkan 4 kartu ringkasan parameter input dan output fuzzy bergaya warm luxury di dalam kontainer card-box."""
    html = """
    <div class="card-box" style="margin-top: 0.6rem;">
        <div class="var-grid">
            <div class="var-card">
                <div>
                    <div class="var-header">
                        <span class="var-name">📍 Lokasi</span>
                        <span class="var-range">0 – 50 km</span>
                    </div>
                    <div class="var-pills">
                        <span class="pill" style="color:#dfc19a; font-weight:600;">Sangat Strategis (0-20 km)</span>
                        <span class="pill" style="color:#c29b68; font-weight:600;">Strategis (10-40 km)</span>
                        <span class="pill" style="color:#c25e5e; font-weight:600;">Tidak Strategis (30-50 km)</span>
                    </div>
                </div>
            </div>
            <div class="var-card">
                <div>
                    <div class="var-header">
                        <span class="var-name">📐 Luas Tanah</span>
                        <span class="var-range">36 – 200 m²</span>
                    </div>
                    <div class="var-pills">
                        <span class="pill" style="color:#b58a58; font-weight:600;">Kecil (36-100 m²)</span>
                        <span class="pill" style="color:#dfc19a; font-weight:600;">Sedang (72-168 m²)</span>
                        <span class="pill" style="color:#8a9a86; font-weight:600;">Luas (140-200 m²)</span>
                    </div>
                </div>
            </div>
            <div class="var-card">
                <div>
                    <div class="var-header">
                        <span class="var-name">🏢 Luas Bangunan</span>
                        <span class="var-range">21 – 150 m²</span>
                    </div>
                    <div class="var-pills">
                        <span class="pill" style="color:#9a7b56; font-weight:600;">Sempit (21-60 m²)</span>
                        <span class="pill" style="color:#c5beb3; font-weight:600;">Sedang (45-115 m²)</span>
                        <span class="pill" style="color:#6e8b74; font-weight:600;">Luas (90-150 m²)</span>
                    </div>
                </div>
            </div>
            <div class="var-card">
                <div>
                    <div class="var-header">
                        <span class="var-name">💰 Harga Rumah</span>
                        <span class="var-range">23 Jt – 2 M</span>
                    </div>
                    <div class="var-pills">
                        <span class="pill" style="color:#dfc19a;">Sgt Murah</span>
                        <span class="pill" style="color:#c29b68;">Murah</span>
                        <span class="pill" style="color:#f5f5f0;">Normal</span>
                        <span class="pill" style="color:#f5c78e;">Mahal</span>
                        <span class="pill" style="color:#c25e5e;">Sgt Mahal</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """
    st.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)


def render_valuation_card(hasil: dict):
    """Menampilkan sertifikat penilaian hasil estimasi properti."""
    kat = hasil["kategori"]
    rupiah_val = hasil["harga_rupiah"]
    kata_terbilang = terbilang(rupiah_val) + " Rupiah"
    inp = hasil["input"]

    kelas_warna = {
        "Sangat Murah": "kat-sangat-murah",
        "Murah": "kat-murah",
        "Normal": "kat-normal",
        "Mahal": "kat-mahal",
        "Sangat Mahal": "kat-sangat-mahal",
    }.get(kat, "kat-normal")

    centroid_str = f"{hasil['harga_juta']/1000:,.2f} Miliar" if hasil['harga_juta'] >= 1000 else f"{hasil['harga_juta']:,.2f} Juta"

    html = f"""
    <div class="valuation-card">
        <div class="valuation-top">
            <div>
                <div class="val-title-sub">HASIL ESTIMASI HARGA RUMAH • CENTROID</div>
                <div class="val-price">{hasil['harga_format']}</div>
                <div class="val-terbilang">"{kata_terbilang}"</div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:0.75rem; font-weight:700; color:#b58a58; margin-bottom:0.4rem; text-transform:uppercase; letter-spacing:0.12em;">KATEGORI HASIL</div>
                <span class="badge-kat {kelas_warna}">★ {kat.upper()}</span>
                <div style="color:#c5beb3; font-size:0.82rem; margin-top:0.6rem;">
                    <b>{len(hasil['aturan_aktif'])}</b> dari 27 aturan aktif
                </div>
            </div>
        </div>
        <div class="val-specs-row">
            <div class="val-spec-item">📍 Jarak ke Pusat Kota: <b>{inp['jarak']:g} km</b></div>
            <div class="val-spec-item">📐 Luas Tanah: <b>{inp['tanah']:g} m²</b></div>
            <div class="val-spec-item">🏢 Luas Bangunan: <b>{inp['bangunan']:g} m²</b></div>
            <div class="val-spec-item">🎯 Nilai Centroid (z*): <b>{centroid_str}</b></div>
        </div>
    </div>
    """
    st.markdown(textwrap.dedent(html).strip(), unsafe_allow_html=True)
