"""
Aplikasi web Fuzzy Kano – Lab IIKK
Jalankan:  streamlit run app.py
"""
import numpy as np
import pandas as pd
import streamlit as st

import fuzzykano as fk

st.set_page_config(page_title="Fuzzy Kano · Lab IIKK", page_icon="assets/owl.png", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,700&family=Poppins:wght@400;600&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label { font-family: 'Poppins', sans-serif; }
h1, h2, h3 { font-family: 'Playfair Display', Georgia, serif !important; color: #1A2A5A !important; }
.judul { font-family: 'Playfair Display', Georgia, serif; font-style: italic; font-weight: 700;
         font-size: 3.4rem; color: #162660; line-height: 1.1; margin: 0 0 .2rem 0; }
.sub { color: #3E4A6E; margin-top: .3rem; }
.badge { display: inline-block; border: 2px solid #162660; border-radius: 40px; padding: 2px 14px;
         font-weight: 600; font-size: .85rem; color: #162660; margin-right: 6px; }
.badge-isi { background: #162660; color: #F1E4D1; }
.badge-oranye { border-color: #E8742A; background: #FBE2CF; color: #8A3A0B; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------- preset atribut
PRESET = {
    "Data RTE (13 atribut)": [
        ("A1", "Rasa yang enak dan konsisten"), ("A2", "Aroma menyenangkan dan tekstur"),
        ("A3", "Memiliki izin BPOM"), ("A4", "Memiliki izin P-IRT"), ("B1", "Pilihan relatif sehat"),
        ("B2", "Cukup menyenangkan"), ("C1", "Kemasan higienis, rapat, aman"),
        ("C2", "Label informasi mudah dipahami"), ("D1", "Ukuran potongan pas & mudah dimakan"),
        ("D2", "Makan lebih cepat tanpa kurangi kenyamanan"), ("E1", "Pilihan tinggi protein"),
        ("F1", "Siap dimakan 3-5 menit"), ("F2", "Hemat waktu saat jadwal kuliah padat")],
    "Data YIA (14 atribut)": [
        ("P1", "Kursi area tunggu nyaman & mencukupi"), ("P2", "Toilet bersih, wangi, berfungsi"),
        ("P3", "Suasana tenang, tidak berisik"), ("P4", "Sirkulasi udara sejuk & segar"),
        ("P5", "Tersedia eskalator vertikal"), ("P6", "Antrian check-in lancar"),
        ("P7", "Pesawat lepas landas tepat waktu"), ("P8", "Pengambilan bagasi cepat"),
        ("P9", "Flight information display akurat"), ("P10", "Petunjuk arah jelas"),
        ("P11", "Banyak pilihan resto, kafe, retail"), ("P12", "Tersedia charging station"),
        ("P13", "Wi-Fi gratis cepat & stabil"), ("P14", "Tersedia fasilitas kesehatan")],
}


@st.cache_data(show_spinner=False)
def baca_file(isi: bytes, nama: str, sheet):
    import io
    if nama.lower().endswith(".csv"):
        try:
            return pd.read_csv(io.BytesIO(isi), encoding="utf-8-sig")
        except Exception:
            return pd.read_csv(io.BytesIO(isi), sep=None, engine="python", encoding="latin-1")
    return pd.read_excel(io.BytesIO(isi), sheet_name=sheet)


@st.cache_data(show_spinner=False)
def daftar_sheet(isi: bytes, nama: str):
    import io
    if nama.lower().endswith(".csv"):
        return [0]
    return pd.ExcelFile(io.BytesIO(isi)).sheet_names


@st.cache_data(show_spinner=False)
def deteksi(df):
    return fk.deteksi_format(df)


@st.cache_data(show_spinner="Menghitung…")
def proses(df, awal, fmt, tata_letak, kode_list, kode_angka):
    return fk.hitung(df, awal, fmt, tata_letak, list(kode_list), kode_angka)


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.image("assets/logo.png", width="stretch")
    st.markdown("### 1 · Upload data")
    up = st.file_uploader("File kuesioner (.xlsx atau .csv)", type=["xlsx", "csv"],
                          help="Satu baris = satu responden. Judul kolom di baris pertama.")

kol_judul, kol_owl = st.columns([5, 1])
with kol_judul:
    st.markdown('<div class="judul">Fuzzy Kano</div>', unsafe_allow_html=True)
    st.markdown('<p class="sub">Olah data kuesioner Kano dan Fuzzy Kano: kategori, Better–Worse, dan scatter plot. '
                'Laboratorium Inovasi Industri Kreatif &amp; Kewirausahaan.</p>', unsafe_allow_html=True)
with kol_owl:
    st.image("assets/owl.png", width=110)

if up is None:
    st.info("Mulai dengan meng-upload file data di panel kiri.")
    c1, c2, c3 = st.columns(3)
    c1.markdown("#### ① Upload\nFile Excel (.xlsx) atau CSV. Satu baris = satu responden, judul kolom di baris 1.")
    c2.markdown("#### ② Cek pengaturan\nKolom awal, format jawaban, dan jumlah atribut ditebak otomatis. Cek tab **Cek data**.")
    c3.markdown("#### ③ Lihat & unduh\nTabel kategori, Better–Worse, scatter plot, dan file Excel hasil.")
    st.markdown("---")
    st.markdown("#### Format data yang didukung")
    st.markdown(
        "| | Fuzzy Kano (contoh: data RTE) | Kano biasa (contoh: data YIA) |\n|---|---|---|\n"
        "| Isi per pertanyaan | 5 kolom persen/desimal: Suka, Mengharapkan, Netral, Toleransi, Tidak suka | 1 kolom: tulisan (“5 (Suka)”, “Netral”) atau kode 1–5 |\n"
        "| Urutan kolom | F1, D1, F2, D2, … (atau semua F dulu, lalu semua D) | sama |\n"
        "| Pengaturan | Format = fuzzy | Format = biasa |")
    st.caption("Hapus data pribadi (nama, nomor HP) sebelum meng-upload, terutama jika aplikasi dipakai online.")
    st.stop()

isi = up.getvalue()
sheets = daftar_sheet(isi, up.name)
file_key = f"{up.name}_{len(isi)}"

with st.sidebar:
    sheet = st.selectbox("Sheet", sheets, key=f"sheet_{file_key}") if len(sheets) > 1 else sheets[0]

df_full = baca_file(isi, up.name, sheet)
if df_full.empty:
    st.error("Sheet ini kosong.")
    st.stop()
det = deteksi(df_full)
k = f"{file_key}_{sheet}"

with st.sidebar:
    st.markdown("### 2 · Pengaturan data")
    st.caption(f"🔎 Deteksi otomatis: {det['alasan']}")
    kolom_awal = st.text_input("Kolom awal jawaban Kano (huruf Excel)", fk.index_ke_huruf(det["awal"]),
                               key=f"awal_{k}").strip().upper()
    fmt = st.radio("Format jawaban", ["fuzzy", "biasa"], index=0 if det["format"] == "fuzzy" else 1,
                   key=f"fmt_{k}", horizontal=True,
                   help="fuzzy = 5 kolom persen per pertanyaan · biasa = 1 kolom per pertanyaan")
    tata_letak = st.radio("Urutan kolom", ["per_atribut", "F_dulu"],
                          format_func={"per_atribut": "F1 D1 F2 D2 …", "F_dulu": "Semua F, lalu semua D"}.get,
                          key=f"tl_{k}", horizontal=True)
    n_atr = int(st.number_input("Jumlah atribut", 1, 200, max(1, det["n_atribut"]), key=f"n_{k}"))
    kode_angka = "1=Suka"
    if fmt == "biasa":
        kode_angka = st.radio("Kalau jawaban hanya angka, angka 1 berarti…", ["1=Suka", "5=Suka"],
                              format_func={"1=Suka": "1 = Suka", "5=Suka": "1 = Tidak suka (5 = Suka)"}.get,
                              key=f"ka_{k}", help="Tidak berpengaruh kalau jawaban berupa tulisan; yang dibaca katanya.")
    semua = st.checkbox(f"Pakai semua responden ({len(df_full)})", True, key=f"semua_{k}")
    n_resp = len(df_full) if semua else int(st.number_input("Jumlah responden (n baris pertama)", 1, len(df_full),
                                                            len(df_full), key=f"nr_{k}"))
    st.markdown("### 3 · Metode")
    metode = st.radio("Penentuan kategori", ["rata-rata", "alpha-cut"],
                      format_func={"rata-rata": "Rata-rata derajat keanggotaan",
                                   "alpha-cut": "α-cut (Lee & Huang)"}.get, key="metode")
    alpha = st.slider("Nilai α", 0.1, 0.9, 0.4, 0.05, key="alpha") if metode == "alpha-cut" else 0.4
    garis_pil = st.radio("Garis kuadran scatter plot", ["rata-rata", "angka"],
                         format_func={"rata-rata": "Rata-rata atribut", "angka": "Angka tetap"}.get, key="garis")
    garis = "rata-rata" if garis_pil == "rata-rata" else st.number_input("Nilai garis", 0.0, 1.0, 0.5, 0.05, key="garis_n")

df = df_full.iloc[:n_resp]
try:
    awal = fk.huruf_ke_index(kolom_awal)
except ValueError as e:
    st.error(str(e))
    st.stop()
lebar = 5 if fmt == "fuzzy" else 1
kebutuhan = max(fk.posisi_kolom(i, j, n_atr, awal, lebar, tata_letak) for i in range(n_atr) for j in "FD") + lebar
if kebutuhan > df.shape[1]:
    st.error(f"Data hanya punya {df.shape[1]} kolom (sampai {fk.index_ke_huruf(df.shape[1]-1)}), tetapi pengaturan "
             f"butuh sampai kolom {fk.index_ke_huruf(kebutuhan-1)}. Kurangi jumlah atribut atau cek kolom awal/format.")
    st.stop()

JENIS = "Fuzzy Kano" if fmt == "fuzzy" else "Kano"
st.markdown(f'<span class="badge badge-isi">{up.name}</span>'
            f'<span class="badge {"" if fmt == "fuzzy" else "badge-oranye"}">{JENIS} · {fmt}</span>'
            f'<span class="badge">{n_resp} responden · {n_atr} atribut</span>'
            f'<span class="badge">Metode: {"rata-rata" if metode == "rata-rata" else f"α-cut {alpha:g}"}</span>',
            unsafe_allow_html=True)

tab_cek, tab_atr, tab_hasil, tab_grafik, tab_unduh = st.tabs(
    ["① Cek data", "② Atribut", "③ Hasil", "④ Grafik", "⑤ Unduh"])

# ---------------------------------------------------------------- atribut
with tab_atr:
    st.markdown("Kode dan nama atribut, **urut sesuai urutan kolom di file**. Bisa diedit langsung di tabel.")
    pilihan_preset = ["Otomatis dari judul kolom"] + [p for p, v in PRESET.items() if len(v) == n_atr]
    preset = st.selectbox("Isi nama atribut dari", pilihan_preset, key=f"preset_{k}_{n_atr}")
    if preset in PRESET:
        awal_atr = pd.DataFrame(PRESET[preset], columns=["Kode", "Nama"])
    else:
        baris = []
        for i in range(n_atr):
            judul = str(df.columns[fk.posisi_kolom(i, "F", n_atr, awal, lebar, tata_letak)])
            informatif = fmt == "biasa" and not judul.lower().startswith(("saya", "unnamed"))
            baris.append((f"X{i+1}", judul[:60] if informatif else f"Atribut {i+1}"))
        awal_atr = pd.DataFrame(baris, columns=["Kode", "Nama"])
    atr = st.data_editor(awal_atr, num_rows="fixed", hide_index=True, width="stretch",
                         key=f"editor_{k}_{n_atr}_{fmt}_{tata_letak}_{kolom_awal}_{preset}")
    kode_list = [str(x).strip() or f"X{i+1}" for i, x in enumerate(atr["Kode"])]
    if len(set(kode_list)) != len(kode_list):
        st.error("Kode atribut tidak boleh sama.")
        st.stop()
    nama_atr = dict(zip(kode_list, atr["Nama"].astype(str)))

# ---------------------------------------------------------------- hitung
per_resp, catatan = proses(df, awal, fmt, tata_letak, tuple(kode_list), kode_angka)
if per_resp.empty:
    with tab_cek:
        st.error("Tidak ada jawaban yang bisa dihitung. Cek kolom awal dan format jawaban.")
    st.stop()
ringkasan = fk.ringkas(per_resp, kode_list, nama_atr, metode, alpha)
tabel_bw = fk.tabel_better_worse(ringkasan)

# ---------------------------------------------------------------- cek data
with tab_cek:
    dipakai = sorted({fk.posisi_kolom(i, j, n_atr, awal, lebar, tata_letak) + t
                      for i in range(n_atr) for j in "FD" for t in range(lebar)})
    blok = df.iloc[:, dipakai]
    if fmt == "fuzzy":
        terbaca = blok.apply(pd.to_numeric, errors="coerce").notna()
    else:
        terbaca = blok.apply(lambda c: c.map(lambda x: fk.baca_kode(x, kode_angka) is not None))
    tak_dikenal = float((blok.notna() & ~terbaca).to_numpy().mean())
    kosong = float(blok.isna().to_numpy().mean())
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Responden dipakai", n_resp)
    m2.metric("Pasangan jawaban dihitung", len(per_resp))
    m3.metric("Sel tidak dikenali", f"{tak_dikenal:.1%}")
    m4.metric("Catatan data", len(catatan))
    if tak_dikenal > 0.05 or kosong > 0.5:
        st.warning("Banyak sel tidak dikenali atau kosong. Kemungkinan kolom awal, format, urutan kolom, "
                   "atau jumlah atribut belum sesuai. Cek tabel di bawah.")
    else:
        st.success("Data terbaca dengan baik.")

    st.markdown("#### Kolom yang dipakai tiap atribut")
    cek = []
    for i, kode in enumerate(kode_list):
        f = fk.posisi_kolom(i, "F", n_atr, awal, lebar, tata_letak)
        d = fk.posisi_kolom(i, "D", n_atr, awal, lebar, tata_letak)
        cek.append({"Kode": kode, "Kolom F": f"{fk.index_ke_huruf(f)}–{fk.index_ke_huruf(f+lebar-1)}",
                    "Judul kolom F": str(df.columns[f])[:70],
                    "Kolom D": f"{fk.index_ke_huruf(d)}–{fk.index_ke_huruf(d+lebar-1)}",
                    "Judul kolom D": str(df.columns[d])[:70]})
    st.dataframe(pd.DataFrame(cek), hide_index=True, width="stretch")

    if fmt == "biasa":
        st.markdown("#### Cara jawaban dibaca")
        nilai_unik = pd.Series(blok.to_numpy().ravel()).dropna().astype(str).value_counts()
        st.dataframe(pd.DataFrame({
            "Jawaban di file": nilai_unik.index,
            "Jumlah": nilai_unik.values,
            "Dibaca sebagai": [fk.PILIHAN[c - 1] if (c := fk.baca_kode(v, kode_angka)) else "TIDAK DIKENALI"
                               for v in nilai_unik.index]}), hide_index=True, width="stretch")

    st.markdown("#### Catatan data")
    if catatan.empty:
        st.write("Tidak ada catatan: semua jawaban lengkap dan totalnya sesuai.")
    else:
        st.caption("Jawaban fuzzy yang totalnya bukan 100% tetap dihitung setelah dibagi totalnya (normalisasi).")
        st.dataframe(catatan, hide_index=True, width="stretch")

# ---------------------------------------------------------------- hasil
with tab_hasil:
    for p in fk.peringatan(ringkasan, metode):
        st.warning(p)
    st.markdown("#### Ringkasan per atribut")
    if metode == "rata-rata":
        st.caption("Nilai A–Q = rata-rata derajat keanggotaan semua responden. Kategori dominan = nilai terbesar.")
    else:
        st.caption(f"Nilai A–Q = jumlah responden yang derajat keanggotaannya ≥ α ({alpha:g}). Kategori dominan = jumlah terbesar.")
    tampil = ringkasan.copy()
    angka = fk.KATEGORI + ["Skor Dominan", "Better", "Worse", "R + Q"]
    tampil[angka] = tampil[angka].astype(float).round(4 if metode == "rata-rata" else 3)
    st.dataframe(tampil, width="stretch")

    st.markdown("#### Better–Worse (format tabel laporan)")
    st.dataframe(tabel_bw, width="stretch")
    st.caption("Better = (A + O) ÷ (A + O + M + I) · Worse = −(O + M) ÷ (A + O + M + I)")

    jml = ringkasan["Kategori"].value_counts()
    st.markdown("**Ringkas:** " + " · ".join(f"{v} atribut {kat}" for kat, v in jml.items()))

# ---------------------------------------------------------------- grafik
fig_sc, bx, by = fk.grafik_scatter(ringkasan, garis, JENIS)
fig_ko = fk.grafik_komposisi(ringkasan, JENIS, metode)
with tab_grafik:
    st.pyplot(fig_sc, width="stretch")
    st.caption(f"Garis kuadran: |Worse| = {bx:.3f}, Better = {by:.3f}. "
               "Kuadran memakai garis ini, sedangkan kategori dominan memakai nilai terbesar; keduanya bisa berbeda.")
    st.pyplot(fig_ko, width="stretch")

# ---------------------------------------------------------------- unduh
with tab_unduh:
    nama_dasar = up.name.rsplit(".", 1)[0]
    pengaturan = {"File": up.name, "Sheet": str(sheet), "Kolom awal": kolom_awal, "Format": fmt,
                  "Urutan kolom": tata_letak, "Jumlah atribut": n_atr, "Jumlah responden": n_resp,
                  "Kode angka": kode_angka, "Metode": metode, "Alpha": alpha if metode == "alpha-cut" else "-",
                  "Garis kuadran": garis}
    st.download_button("⬇️ Unduh hasil (Excel)", fk.ke_excel(ringkasan, tabel_bw, per_resp, catatan, pengaturan),
                       file_name=f"hasil_{nama_dasar}.xlsx", width="stretch",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Scatter plot (PNG)", fk.fig_ke_png(fig_sc), file_name=f"scatter_{nama_dasar}.png",
                       mime="image/png", width="stretch")
    c2.download_button("⬇️ Grafik komposisi (PNG)", fk.fig_ke_png(fig_ko), file_name=f"komposisi_{nama_dasar}.png",
                       mime="image/png", width="stretch")
    st.caption("File Excel berisi sheet ringkasan, better_worse, per_responden, catatan_data, dan pengaturan.")

st.markdown("---")
st.caption("Metode: normalisasi → matriks F × D → jumlah per kategori (tabel evaluasi Kano) → rata-rata atau α-cut "
           "→ kategori dominan → Better & Worse. Hasil sama dengan template Python, R, dan Excel manual.")
