"""
app.py - Aplikasi Web Sistem Penentuan Harga Rumah (Fuzzy Mamdani).
Modul utama Streamlit: Mengatur navigasi halaman, form input, dan memanggil modul-modul independen.
"""
import os
import sys

# AUTO-LAUNCHER: Otomatis menjalankan 'streamlit run' jika dijalankan dengan tombol Play ▶️
if __name__ == "__main__":
    try:
        from streamlit.runtime import exists as runtime_exists
        if not runtime_exists():
            import subprocess
            subprocess.run([
                sys.executable, "-m", "streamlit", "run",
                os.path.abspath(__file__),
                "--browser.gatherUsageStats=false"
            ])
            sys.exit(0)
    except Exception:
        pass

from datetime import datetime
import io
import textwrap
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import importlib
import components
import fuzzy_logic
import visualisasi
import database
importlib.reload(components)
importlib.reload(fuzzy_logic)
importlib.reload(visualisasi)
importlib.reload(database)

# 1. Modul Komponen Tampilan & CSS
from components import (muat_css, render_hero, render_panduan,
                        render_parameter_cards,
                        render_top_navbar, render_valuation_card,
                        render_vista_hero)

# 2. Modul Basis Data SQLite
from database import (ambil_dataset, ambil_semua_riwayat, hapus_riwayat_by_id,
                      hapus_semua_riwayat, init_db, simpan_riwayat,
                      tambah_data_rumah)

# 3. Modul Logika Fuzzy Mamdani
from fuzzy_logic import (FUNGSI_KEANGGOTAAN, NAMA_VARIABEL, RULE_BASE, InputTidakValid,
                         baris_riwayat, evaluasi_dataset, format_rupiah,
                         hitung_harga, hitung_mae_rmse)

# 4. Modul Visualisasi Grafik Matplotlib
from visualisasi import (plot_evaluasi, plot_fungsi_keanggotaan, plot_fuzzifikasi_variabel,
                         plot_inferensi, plot_kurva_variabel, plot_perbandingan_harga)

# Inisialisasi basis data SQLite
init_db()

# Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="Estimasi Harga Rumah • Fuzzy Mamdani",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Muat Styling CSS Global
muat_css()

# Inisialisasi session state
if "riwayat" not in st.session_state:
    st.session_state["riwayat"] = []


@st.cache_data
def muat_evaluasi():
    return evaluasi_dataset(ambil_dataset())


# ---------------------------------------------------------------------------
# 1. Halaman Dashboard
# ---------------------------------------------------------------------------
def halaman_dashboard():
    df_riwayat = ambil_semua_riwayat()
    # Menampilkan Vista-style full-bleed hero banner
    render_vista_hero(len(df_riwayat))

    with st.container():
        render_panduan()
        st.markdown('<h3 class="section-title">Variabel & Himpunan Keanggotaan Fuzzy</h3>', unsafe_allow_html=True)
        render_parameter_cards()
        st.write("")
        st.info("💡 **Informasi:** Aplikasi ini hanya simulasi, bukan pengujian atau keputusan harga rumah yang resmi.")


# ---------------------------------------------------------------------------
# 2. Tampilan Hasil Estimasi
# ---------------------------------------------------------------------------
def tampilkan_hasil(hasil):
    render_valuation_card(hasil)
    inp = hasil["input"]

    t1, t2, t3, t4, t5, t6 = st.tabs([
        "📊 1. Hasil Fuzzifikasi",
        "📜 2. Aturan Aktif",
        "⚡ 3. Hasil Agregasi",
        "🎯 4. Hasil Defuzzifikasi",
        "📋 5. Ringkasan JSON",
        "💡 6. Interpretasi"
    ])

    with t1:
        pemetaan = [("lokasi", inp["jarak"]), ("tanah", inp["tanah"]), ("bangunan", inp["bangunan"])]
        kolom = st.columns(3)
        for kol, (var, v) in zip(kolom, pemetaan):
            with kol:
                fig = plot_fuzzifikasi_variabel(var, v)
                st.pyplot(fig)
                plt.close(fig)

                tabel = pd.DataFrame({
                    "Himpunan": list(hasil["fuzzifikasi"][var].keys()),
                    "Derajat Keanggotaan (μ)": [round(m, 4) for m in hasil["fuzzifikasi"][var].values()]
                })
                st.dataframe(tabel, hide_index=True, width="stretch")

    with t2:
        st.markdown(f"**Daftar {len(hasil['aturan_aktif'])} Aturan yang Teraktivasi (α-predikat > 0):**")
        aktif = pd.DataFrame(hasil["aturan_aktif"])
        if not aktif.empty:
            aktif = aktif.rename(columns={
                "no": "No Rule", "lokasi": "Lokasi", "tanah": "Luas Tanah",
                "bangunan": "Luas Bangunan", "harga": "Konsekuen",
                "mu_lokasi": "μ Lokasi", "mu_tanah": "μ Tanah",
                "mu_bangunan": "μ Bangunan", "alpha": "α-predikat (MIN)"
            })
            st.dataframe(aktif.round(4), hide_index=True, width="stretch")
        else:
            st.warning("Tidak ada aturan yang aktif.")

    with t3:
        fig = plot_inferensi(hasil)
        st.pyplot(fig)
        plt.close(fig)
        st.caption("ℹ️ **Grafik Kiri:** Implikasi MIN tiap aturan aktif. **Grafik Kanan:** Agregasi MAX seluruh aturan dan titik centroid.")

    with t4:
        c_left, c_right = st.columns([1, 1])
        with c_left:
            st.markdown("#### Formula Defuzzifikasi Centroid (Titik Berat):")
            st.latex(r"z^{*} = \frac{\int z \cdot \mu(z) \, dz}{\int \mu(z) \, dz} \approx \frac{\sum z \cdot \mu(z)}{\sum \mu(z)}")
            if hasil['harga_juta'] >= 1000:
                st.write(f"Titik berat centroid: **{hasil['harga_juta']/1000:,.2f} Miliar rupiah ({hasil['harga_juta']:,.2f} Juta)** = **{hasil['harga_format']}**")
            else:
                st.write(f"Titik berat centroid: **{hasil['harga_juta']:,.2f} juta rupiah** = **{hasil['harga_format']}**")
        with c_right:
            st.markdown("#### Derajat Keanggotaan pada Nilai Centroid:")
            derajat_df = pd.DataFrame({
                "Kategori Harga": list(hasil["derajat_kategori"].keys()),
                "μ pada Centroid": [round(v, 4) for v in hasil["derajat_kategori"].values()]
            })
            st.dataframe(derajat_df, hide_index=True, width="stretch")
            st.success(f"Kategori terpilih adalah **{hasil['kategori']}**.")

    with t5:
        st.json({
            "parameter_input": inp,
            "jumlah_aturan_aktif": len(hasil["aturan_aktif"]),
            "nomor_aturan_aktif": [r["no"] for r in hasil["aturan_aktif"]],
            "estimasi_juta": round(hasil["harga_juta"], 4),
            "estimasi_rupiah": hasil["harga_rupiah"],
            "kategori": hasil["kategori"]
        })

    with t6:
        st.markdown("#### 💡 Interpretasi & Analisis Keputusan Fuzzy Mamdani")
        st.markdown(
            f"Berdasarkan proses inferensi logika fuzzy Mamdani, properti dengan spesifikasi "
            f"jarak **{inp['jarak']} km** ke pusat kota, luas tanah **{inp['tanah']} m²**, "
            f"dan luas bangunan **{inp['bangunan']} m²** menghasilkan estimasi nilai sebesar "
            f"**{hasil['harga_format']}** dengan klasifikasi pasar **{hasil['kategori']}**."
        )

        st.write("")
        # 1. Dekomposisi Parameter Input
        st.markdown("##### 🔍 1. Analisis Kontribusi Parameter Masukan")
        c1, c2, c3 = st.columns(3)

        # Lokasi
        lok_dom = max(hasil["fuzzifikasi"]["lokasi"].items(), key=lambda x: x[1])
        with c1:
            st.markdown(f"""
            <div style="background:#1f1c19; border:1px solid rgba(194, 155, 104, 0.25); border-top: 3px solid #dfc19a; border-radius:10px; padding:1.2rem; height:100%;">
                <div style="font-size:0.8rem; font-weight:700; color:#dfc19a; letter-spacing:0.1em; text-transform:uppercase;">📍 Lokasi / Jarak</div>
                <div style="font-size:1.3rem; font-weight:700; color:#ffffff; margin:0.3rem 0;">{inp['jarak']} km</div>
                <div style="font-size:0.88rem; color:rgba(245,245,240,0.85); line-height:1.4;">
                    Status dominan <b>{lok_dom[0]}</b> (μ = {lok_dom[1]:.2f}). 
                    {'Lokasi sangat dekat dengan pusat aktivitas perkotaan yang memberikan premi nilai tinggi.' if inp['jarak'] <= 15 else 'Jarak moderat menuju pusat kota dengan aksesibilitas seimbang.' if inp['jarak'] <= 30 else 'Lokasi suburban/pinggiran dengan mobilitas lebih rendah namun lingkungan lebih tenang.'}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Tanah
        tnh_dom = max(hasil["fuzzifikasi"]["tanah"].items(), key=lambda x: x[1])
        with c2:
            st.markdown(f"""
            <div style="background:#1f1c19; border:1px solid rgba(194, 155, 104, 0.25); border-top: 3px solid #dfc19a; border-radius:10px; padding:1.2rem; height:100%;">
                <div style="font-size:0.8rem; font-weight:700; color:#dfc19a; letter-spacing:0.1em; text-transform:uppercase;">📐 Luas Tanah</div>
                <div style="font-size:1.3rem; font-weight:700; color:#ffffff; margin:0.3rem 0;">{inp['tanah']} m²</div>
                <div style="font-size:0.88rem; color:rgba(245,245,240,0.85); line-height:1.4;">
                    Status dominan <b>{tnh_dom[0]}</b> (μ = {tnh_dom[1]:.2f}). 
                    {'Kavling tanah kompak dan efisien, cocok untuk hunian keluarga inti.' if inp['tanah'] <= 100 else 'Kavling tanah proporsional dengan ruang terbuka dan halaman memadai.' if inp['tanah'] <= 150 else 'Kavling tanah luas yang memberikan fleksibilitas pengembangan jangka panjang.'}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Bangunan
        bgn_dom = max(hasil["fuzzifikasi"]["bangunan"].items(), key=lambda x: x[1])
        with c3:
            st.markdown(f"""
            <div style="background:#1f1c19; border:1px solid rgba(194, 155, 104, 0.25); border-top: 3px solid #dfc19a; border-radius:10px; padding:1.2rem; height:100%;">
                <div style="font-size:0.8rem; font-weight:700; color:#dfc19a; letter-spacing:0.1em; text-transform:uppercase;">🏢 Luas Bangunan</div>
                <div style="font-size:1.3rem; font-weight:700; color:#ffffff; margin:0.3rem 0;">{inp['bangunan']} m²</div>
                <div style="font-size:0.88rem; color:rgba(245,245,240,0.85); line-height:1.4;">
                    Status dominan <b>{bgn_dom[0]}</b> (μ = {bgn_dom[1]:.2f}). 
                    {'Struktur bangunan minimalis berbiaya konstruksi ekonomis.' if inp['bangunan'] <= 60 else 'Struktur bangunan menengah dengan tata ruang keluarga yang cukup.' if inp['bangunan'] <= 110 else 'Bangunan sangat luas dengan utilitas ruang maksimal berstandar premium.'}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")
        # 2. Aturan Penentu & Mekanisme Mamdani
        st.markdown("##### 📜 2. Aturan Penentu (Firing Strength Terkuat)")
        if hasil["aturan_aktif"]:
            aturan_terkuat = max(hasil["aturan_aktif"], key=lambda r: r["alpha"])
            st.info(
                f"Dari total **{len(hasil['aturan_aktif'])} aturan aktif**, pemicu paling dominan adalah "
                f"**Aturan #{aturan_terkuat['no']}** dengan kekuatan api (firing strength) **α = {aturan_terkuat['alpha']:.4f}**:\n\n"
                f"> **JIKA** Lokasi *{aturan_terkuat['lokasi']}* (μ={aturan_terkuat['mu_lokasi']:.2f}) "
                f"**DAN** Tanah *{aturan_terkuat['tanah']}* (μ={aturan_terkuat['mu_tanah']:.2f}) "
                f"**DAN** Bangunan *{aturan_terkuat['bangunan']}* (μ={aturan_terkuat['mu_bangunan']:.2f}) "
                f"**MAKA** Harga **{aturan_terkuat['harga']}**.\n\n"
                f"Kombinasi aturan inilah yang paling kuat menarik titik berat defuzzifikasi (*centroid*) "
                f"ke rentang estimasi **{hasil['harga_format']}**."
            )
        else:
            st.warning("Tidak ada aturan yang teraktivasi dengan α-predikat > 0.")

        st.write("")
        # 3. Rekomendasi & Valuasi Pasar
        st.markdown("##### 🏛️ 3. Kesimpulan & Rekomendasi Properti")
        
        kat = hasil["kategori"]
        if kat in ("Sangat Murah", "Murah"):
            rekomendasi_teks = (
                "Properti ini berada pada rentang harga **terjangkau (starter home / budget-friendly)**. "
                "Sangat ideal bagi pembeli rumah pertama (first-time homebuyer) atau investor yang mencari "
                "potensi sewa (rental yield) dengan modal awal yang efisien."
            )
        elif kat == "Normal":
            rekomendasi_teks = (
                "Properti ini berada pada kelas **harga pasar wajar (fair market value)**. "
                "Keseimbangan antara lokasi, ketersediaan tanah, dan luas bangunan menjadikan properti ini "
                "memiliki likuiditas transaksi tinggi dan risiko apresiasi harga yang stabil."
            )
        else:
            rekomendasi_teks = (
                "Properti ini tergolong pada kelas **premium / mewah (high-end property)**. "
                "Faktor pendorong utama adalah keunggulan lokasi yang sangat strategis dan/atau dimensi properti "
                "yang luas, menjadikannya aset bernilai tinggi dengan prestise dan potensi apresiasi modal (capital gain) kuat."
            )

        st.markdown(f"""
        <div style="background: rgba(194, 155, 104, 0.08); border: 1px solid rgba(194, 155, 104, 0.3); border-radius: 10px; padding: 1.25rem 1.5rem;">
            <div style="font-weight: 700; color: #dfc19a; margin-bottom: 0.4rem; font-size: 0.95rem;">
                📌 Rekomendasi Penilaian Properti:
            </div>
            <div style="color: #f5f5f0; line-height: 1.6; font-size: 0.9rem;">
                {rekomendasi_teks}
            </div>
        </div>
        """, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# 3. Halaman Hitung Estimasi
# ---------------------------------------------------------------------------
def halaman_hitung():
    render_hero("🧮 Hitung Estimasi Harga Rumah",
                "Kalkulator estimasi harga rumah otomatis menggunakan inferensi Fuzzy Mamdani.")

    st.markdown("##### ⚡ Pilih Contoh Profil Rumah Cepat:")
    p1, p2, p3, p4 = st.columns(4)

    if p1.button("🏡 Tipe Kecil (Pinggiran)", use_container_width=True, help="Jarak 28 km, Tanah 60 m², Bangunan 36 m²"):
        st.session_state["def_jarak"] = 28.0
        st.session_state["def_tanah"] = 60.0
        st.session_state["def_bangunan"] = 36.0
        st.rerun()

    if p2.button("🏠 Tipe Sedang (Menengah)", use_container_width=True, help="Jarak 15 km, Tanah 100 m², Bangunan 70 m²"):
        st.session_state["def_jarak"] = 15.0
        st.session_state["def_tanah"] = 100.0
        st.session_state["def_bangunan"] = 70.0
        st.rerun()

    if p3.button("🏘️ Tipe Luas (Strategis)", use_container_width=True, help="Jarak 8 km, Tanah 150 m², Bangunan 110 m²"):
        st.session_state["def_jarak"] = 8.0
        st.session_state["def_tanah"] = 150.0
        st.session_state["def_bangunan"] = 110.0
        st.rerun()

    if p4.button("🏰 Tipe Mewah (Pusat Kota)", use_container_width=True, help="Jarak 3 km, Tanah 190 m², Bangunan 140 m²"):
        st.session_state["def_jarak"] = 3.0
        st.session_state["def_tanah"] = 190.0
        st.session_state["def_bangunan"] = 140.0
        st.rerun()

    val_jarak    = float(st.session_state.get("def_jarak",    10.0))
    val_tanah    = float(st.session_state.get("def_tanah",   120.0))
    val_bangunan = float(st.session_state.get("def_bangunan", 70.0))

    with st.form("form_hitung_rumah"):
        st.markdown("##### 📝 Formulir Spesifikasi Rumah:")
        k1, k2, k3 = st.columns(3)

        with k1:
            jarak = st.number_input(
                "📍 Jarak ke Pusat Kota (km)",
                min_value=0.0, max_value=50.0,
                value=val_jarak, step=0.5, format="%.1f",
                help="Rentang: 0 – 50 km."
            )
            st.caption(f"Status lokasi: **{'Sangat Strategis' if jarak <= 15 else 'Strategis' if jarak <= 30 else 'Tidak Strategis'}**")

        with k2:
            tanah = st.number_input(
                "📐 Luas Tanah (m²)",
                min_value=36.0, max_value=200.0,
                value=val_tanah, step=5.0, format="%.0f",
                help="Rentang: 36 – 200 m²."
            )
            st.caption(f"Status tanah: **{'Kecil' if tanah <= 120 else 'Sedang' if tanah <= 160 else 'Luas'}**")

        with k3:
            bangunan = st.number_input(
                "🏢 Luas Bangunan (m²)",
                min_value=21.0, max_value=150.0,
                value=val_bangunan, step=5.0, format="%.0f",
                help="Rentang: 21 – 150 m²."
            )
            st.caption(f"Status bangunan: **{'Sempit' if bangunan <= 80 else 'Sedang' if bangunan <= 120 else 'Luas'}**")

        kirim = st.form_submit_button("🚀 Hitung Estimasi Nilai Rumah", type="primary", use_container_width=True)

    if kirim:
        try:
            hasil = hitung_harga(jarak, tanah, bangunan)
        except InputTidakValid as e:
            st.error(f"⚠️ {e}")
            return
        except Exception as e:
            st.error(f"Terjadi kesalahan saat menghitung: {e}")
            return

        waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        simpan_riwayat(hasil, waktu_sekarang)
        st.session_state["hasil_terakhir"] = hasil
        st.session_state["riwayat"].append(baris_riwayat(hasil, waktu_sekarang))
        st.success("✅ Estimasi berhasil dihitung dan otomatis tersimpan ke basis data SQLite!")

    if "hasil_terakhir" in st.session_state:
        st.write("")
        tampilkan_hasil(st.session_state["hasil_terakhir"])


# ---------------------------------------------------------------------------
# 4. Halaman Fungsi Keanggotaan
# ---------------------------------------------------------------------------
def halaman_fungsi():
    render_hero("📈 Fungsi Keanggotaan Fuzzy",
                "Visualisasi kurva himpunan keanggotaan untuk seluruh variabel masukan dan luaran.")

    col_kiri, col_kanan = st.columns(2)
    with col_kiri:
        fig_lok = plot_kurva_variabel("lokasi")
        st.pyplot(fig_lok, use_container_width=True)
        plt.close(fig_lok)

        fig_bgn = plot_kurva_variabel("bangunan")
        st.pyplot(fig_bgn, use_container_width=True)
        plt.close(fig_bgn)

    with col_kanan:
        fig_tnh = plot_kurva_variabel("tanah")
        st.pyplot(fig_tnh, use_container_width=True)
        plt.close(fig_tnh)

        fig_hrg = plot_kurva_variabel("harga")
        st.pyplot(fig_hrg, use_container_width=True)
        plt.close(fig_hrg)

    st.markdown("### 📋 Parameter Matematis Tiap Himpunan")
    baris = []
    for var, himpunan in FUNGSI_KEANGGOTAAN.items():
        for lab, (jenis, p) in himpunan.items():
            baris.append({
                "Variabel": NAMA_VARIABEL[var],
                "Himpunan": lab,
                "Bentuk Kurva": "Segitiga (trimf)" if jenis == "tri" else "Trapesium (trapmf)",
                "Parameter (a, b, c, d)": str(p)
            })
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")


# ---------------------------------------------------------------------------
# 5. Halaman Basis 27 Aturan
# ---------------------------------------------------------------------------
def halaman_aturan():
    render_hero("📜 Basis 27 Aturan Fuzzy IF-THEN",
                "Kombinasi lengkap 3 variabel input (3 x 3 x 3 = 27 aturan) dengan relasi monotonik naik.")

    c_filter, _ = st.columns([1, 2])
    with c_filter:
        filter_harga = st.selectbox(
            "Filter Berdasarkan Output Harga:",
            ["Semua (27 Aturan)", "Sangat Murah", "Murah", "Normal", "Mahal", "Sangat Mahal"]
        )

    df_rules = pd.DataFrame(RULE_BASE).rename(columns={
        "no": "No Rule", "lokasi": "Lokasi Input", "tanah": "Luas Tanah Input",
        "bangunan": "Luas Bangunan Input", "harga": "Konsekuen Harga Rumah"
    })

    if filter_harga != "Semua (27 Aturan)":
        df_rules = df_rules[df_rules["Konsekuen Harga Rumah"] == filter_harga]

    st.dataframe(df_rules, hide_index=True, width="stretch", height=520)


# ---------------------------------------------------------------------------
# 6. Halaman Dataset
# ---------------------------------------------------------------------------
def halaman_dataset():
    render_hero("📊 Dataset Rumah",
                "Data sampel rumah yang tersimpan di SQLite.")

    try:
        df = muat_evaluasi()
    except Exception as e:
        st.error(f"Dataset tidak dapat dimuat: {e}")
        return

    mae, rmse = hitung_mae_rmse(df["Harga_Aktual"], df["Harga_Prediksi_Fuzzy"])
    mean_err = float(df["Galat_Persen"].mean())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Sampel Data", f"{len(df)} Rumah")
    m2.metric("MAE (Rata-rata Galat)", format_rupiah(mae / 1e6))
    m3.metric("RMSE", format_rupiah(rmse / 1e6))
    m4.metric("Rata-rata Galat", f"{mean_err:.2f}%")

    with st.expander("➕ Tambah Data Rumah Baru ke Basis Data SQLite"):
        with st.form("form_tambah_rumah"):
            t_col1, t_col2, t_col3 = st.columns(3)
            with t_col1:
                t_kode = st.text_input("Kode Rumah", value=f"RMH-{len(df)+1:03d}")
                t_jarak = st.number_input("Jarak (km)", min_value=0.0, max_value=50.0, value=12.0, step=0.5)
            with t_col2:
                t_tanah = st.number_input("Luas Tanah (m²)", min_value=36.0, max_value=200.0, value=120.0, step=5.0)
                t_bangunan = st.number_input("Luas Bangunan (m²)", min_value=21.0, max_value=150.0, value=80.0, step=5.0)
            with t_col3:
                t_harga_aktual = st.number_input("Harga Aktual (Juta Rp)", min_value=23.0, max_value=2000.0, value=650.0, step=10.0)
                t_simpan = st.form_submit_button("Simpan Data ke SQLite", type="primary", use_container_width=True)

            if t_simpan:
                try:
                    pred_res = hitung_harga(t_jarak, t_tanah, t_bangunan)
                    tambah_data_rumah(
                        t_kode, t_jarak, t_tanah, t_bangunan,
                        int(t_harga_aktual * 1_000_000),
                        pred_res["harga_rupiah"]
                    )
                    st.success(f"✅ Data rumah {t_kode} berhasil disimpan ke SQLite!")
                    st.cache_data.clear()
                    st.rerun()
                except Exception as ex:
                    st.error(f"Gagal menyimpan data: {ex}")

    st.markdown("### 📋 Data Sampel dari Tabel `dataset_rumah` (SQLite)")
    tampil = df.copy()
    for kol in ["Harga_Aktual", "Harga_Prediksi_Fuzzy", "Selisih", "Galat_Absolut"]:
        tampil[kol] = (tampil[kol] / 1e6).round(2)
    tampil["Galat_Persen"] = tampil["Galat_Persen"].round(2)
    tampil = tampil.rename(columns={
        "Harga_Aktual": "Harga Aktual (Jt)",
        "Harga_Prediksi_Fuzzy": "Prediksi Fuzzy (Jt)",
        "Selisih": "Selisih (Jt)",
        "Galat_Absolut": "Galat Absolut (Jt)",
        "Galat_Persen": "Galat (%)"
    })
    st.dataframe(tampil, hide_index=True, width="stretch")

    st.markdown("### 📈 Grafik Perbandingan & Distribusi Galat")
    fig_comp = plot_perbandingan_harga(df)
    st.pyplot(fig_comp)
    plt.close(fig_comp)

    fig_err = plot_evaluasi(df)
    st.pyplot(fig_err)
    plt.close(fig_err)


# ---------------------------------------------------------------------------
# 7. Halaman Riwayat
# ---------------------------------------------------------------------------
def halaman_riwayat():
    render_hero("🕘 Riwayat Perhitungan",
                "Data perhitungan disimpan secara persisten di tabel riwayat_estimasi pada database.db.")

    df_riwayat = ambil_semua_riwayat()

    if df_riwayat.empty:
        st.info("💡 Belum ada riwayat perhitungan di database. Buka menu **Hitung Estimasi** untuk mulai menghitung.")
        return

    c_stat, c_filter = st.columns([2, 1])
    with c_stat:
        st.markdown(f"**Total Data Tersimpan:** `{len(df_riwayat)}` transaksi")
    with c_filter:
        pilih_kat = st.selectbox(
            "Filter Kategori:",
            ["Semua Kategori", "Sangat Murah", "Murah", "Normal", "Mahal", "Sangat Mahal"]
        )

    tampil_riwayat = df_riwayat.copy()
    if pilih_kat != "Semua Kategori":
        tampil_riwayat = tampil_riwayat[tampil_riwayat["Kategori"] == pilih_kat]

    st.dataframe(tampil_riwayat, hide_index=True, width="stretch")

    st.write("")
    df_pilihan = tampil_riwayat if not tampil_riwayat.empty else df_riwayat
    opsi_riwayat = {
        f"ID #{row['ID']} • {row['Kategori']} (Rp {int(row['Estimasi Harga (Rp)']):,})": int(row['ID'])
        for _, row in df_pilihan.iterrows()
    }

    def _ekspor_excel(df_data):
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df_data.to_excel(writer, index=False, sheet_name="Riwayat Estimasi")
        return buf.getvalue()

    @st.dialog("Konfirmasi Kosongkan Baris")
    def dialog_konfirmasi_hapus(id_target, teks_target):
        st.markdown("Apakah Anda yakin ingin mengosongkan/menghapus baris riwayat ini dari database?")
        st.warning(f"**{teks_target}**")
        col_ya, col_batal = st.columns(2)
        with col_ya:
            if st.button("🗑️ Ya, Kosongkan", type="primary", use_container_width=True):
                if hapus_riwayat_by_id(id_target):
                    st.session_state["riwayat"] = []
                    st.cache_data.clear()
                    st.session_state["seq_hapus"] = st.session_state.get("seq_hapus", 0) + 1
                    st.rerun()
                else:
                    st.error("Gagal menghapus baris dari database.")
        with col_batal:
            if st.button("Batal", use_container_width=True):
                st.session_state["seq_hapus"] = st.session_state.get("seq_hapus", 0) + 1
                st.rerun()

    col1, col2, col3 = st.columns([1.2, 2.0, 1.8], vertical_alignment="center")
    with col1:
        st.download_button(
            "📊 Unduh Excel (.xlsx)",
            data=_ekspor_excel(tampil_riwayat),
            file_name=f"riwayat_database_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with col2:
        seq_hapus = st.session_state.get("seq_hapus", 0)
        pilihan_item = st.selectbox(
            "Kosongkan Baris Terpilih",
            options=list(opsi_riwayat.keys()),
            index=None,
            placeholder="🗑️ Kosongkan Baris Terpilih",
            key=f"select_hapus_satuan_{seq_hapus}",
            label_visibility="collapsed"
        )
    with col3:
        if st.button("🗑️ Kosongkan Seluruh Riwayat Database", use_container_width=True):
            hapus_semua_riwayat()
            st.session_state["riwayat"] = []
            st.cache_data.clear()
            st.success("Riwayat database berhasil dikosongkan.")
            st.rerun()

    if pilihan_item and pilihan_item in opsi_riwayat:
        id_terpilih = opsi_riwayat[pilihan_item]
        dialog_konfirmasi_hapus(id_terpilih, pilihan_item)


# ---------------------------------------------------------------------------
# Navigasi Menu Header Atas (Top Navbar)
# ---------------------------------------------------------------------------
HALAMAN = {
    "Dashboard": halaman_dashboard,
    "Hitung Estimasi": halaman_hitung,
    "Fungsi Keanggotaan": halaman_fungsi,
    "Basis Aturan": halaman_aturan,
    "Dataset": halaman_dataset,
    "Riwayat": halaman_riwayat
}

# Navigasi cepat via URL query param (misal klik 'Get Started' di hero)
if "nav" in st.query_params:
    target_nav = st.query_params["nav"]
    if target_nav in HALAMAN:
        st.session_state["nav_halaman"] = target_nav
    del st.query_params["nav"]

# 1. Top Navbar konsisten di bagian paling atas (interaktif)
pilihan = render_top_navbar(HALAMAN)

# 2. Render halaman yang sedang dipilih
HALAMAN[pilihan]()