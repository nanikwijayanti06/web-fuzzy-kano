"""
Mesin perhitungan Fuzzy Kano / Kano biasa.
Dipakai oleh app.py (Streamlit). Isinya sama dengan template Python & R:
normalisasi -> matriks F x D -> jumlah per kategori -> rata-rata (atau alpha-cut)
-> kategori dominan -> Better & Worse.
"""
import io
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PILIHAN = ["Suka", "Mengharapkan", "Netral", "Toleransi", "TidakSuka"]
KATEGORI = ["A", "M", "O", "I", "R", "Q"]
NAMA_KATEGORI = {"A": "Attractive", "M": "Must-be", "O": "One-dimensional",
                 "I": "Indifferent", "R": "Reverse", "Q": "Questionable"}
TABEL_KANO = [
    ["Q", "A", "A", "A", "O"],   # F = Suka
    ["R", "I", "I", "I", "M"],   # F = Mengharapkan
    ["R", "I", "I", "I", "M"],   # F = Netral
    ["R", "I", "I", "I", "M"],   # F = Toleransi
    ["R", "R", "R", "R", "Q"],   # F = TidakSuka
]
# indeks kategori untuk tiap sel matriks 5x5
_IDX = np.array([[KATEGORI.index(c) for c in baris] for baris in TABEL_KANO])
INTERPRETASI = {
    "O": "Satisfaction increases when attribute performance improves",
    "M": "Basic requirement; absence causes dissatisfaction",
    "A": "Delights when present; absence does not cause dissatisfaction",
    "I": "Little effect on satisfaction either way",
    "R": "Presence may reduce satisfaction",
    "Q": "Questionable answers; check the question/data",
}
WARNA = {"M": "#162660", "O": "#4A72B2", "A": "#E8742A", "I": "#88AAD4", "R": "#B23A48", "Q": "#9A8F7A"}


# ------------------------------------------------------------------ kolom
def huruf_ke_index(huruf: str) -> int:
    """'A' -> 0, 'L' -> 11, 'AA' -> 26."""
    n = 0
    for ch in huruf.strip().upper():
        if not ("A" <= ch <= "Z"):
            raise ValueError(f"Huruf kolom tidak valid: {huruf}")
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def index_ke_huruf(i: int) -> str:
    i += 1
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def posisi_kolom(k, jenis, n_atr, awal, lebar, tata_letak):
    """Indeks kolom pertama (mulai 0) untuk atribut ke-k (mulai 0), jenis 'F' atau 'D'."""
    if tata_letak == "per_atribut":
        return awal + 2 * lebar * k + (0 if jenis == "F" else lebar)
    if tata_letak == "F_dulu":
        return awal + lebar * k + (0 if jenis == "F" else lebar * n_atr)
    raise ValueError("tata_letak harus 'per_atribut' atau 'F_dulu'")


# ------------------------------------------------------------------ jawaban
def baca_kode(x, kode_angka="1=Suka"):
    """Jawaban tunggal -> nomor pilihan 1..5 (1 Suka ... 5 Tidak suka), atau None.
    Kalau ada tulisannya, yang dibaca KATANYA (angka di depannya diabaikan)."""
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return None
    t = str(x).strip().lower()
    if t == "" or t == "nan":
        return None
    if re.search("[a-z]", t):
        for pola, kode in (("tidak suka|dislike", 5), ("harap|harus|wajib|must|expect", 2),
                           ("netral|neutral|tidak peduli|biasa saja", 3),
                           ("toleran|bisa menerima|live", 4), ("suka|like", 1)):
            if re.search(pola, t):
                return kode
        return None
    try:
        n = float(t)
    except ValueError:
        return None
    if n not in (1, 2, 3, 4, 5):
        return None
    n = int(n)
    return 6 - n if kode_angka == "5=Suka" else n


def _angka(series):
    return pd.to_numeric(series, errors="coerce")


# ------------------------------------------------------------------ deteksi
def deteksi_format(df: pd.DataFrame) -> dict:
    """Tebak kolom awal, format jawaban, dan jumlah atribut."""
    ncol = df.shape[1]
    dikenal_teks = []
    angka_ok = []
    for j in range(ncol):
        kol = df.iloc[:, j]
        isi = kol.dropna()
        if len(isi) == 0:
            dikenal_teks.append(0.0)
            angka_ok.append(0.0)
            continue
        dikenal_teks.append(np.mean([bool(re.search("[a-zA-Z]", str(v))) and baca_kode(v) is not None for v in isi]))
        a = _angka(isi)
        angka_ok.append(float(((a >= 0) & (a <= 100)).mean()))

    # 1) jawaban tulisan (Kano biasa)
    for j in range(ncol):
        if dikenal_teks[j] >= 0.8:
            n = 0
            while j + n < ncol and dikenal_teks[j + n] >= 0.8:
                n += 1
            if n >= 2:
                return {"awal": j, "format": "biasa", "n_atribut": n // 2, "tata_letak": "per_atribut",
                        "alasan": f"Kolom {index_ke_huruf(j)} dst. berisi tulisan jawaban Kano ({n} kolom)."}

    # 2) jawaban persen/desimal (fuzzy): 5 kolom berurutan yang totalnya ~100 atau ~1
    for j in range(ncol - 4):
        if min(angka_ok[j:j + 5]) < 0.9:
            continue
        blok = df.iloc[:, j:j + 5].apply(_angka).fillna(0)
        total = blok.sum(axis=1)
        if ((total.round(6).isin([100, 1])).mean() >= 0.8) and (blok.max(axis=1) <= 100).all():
            n = 0
            while j + 5 * (n + 1) <= ncol:
                b = df.iloc[:, j + 5 * n:j + 5 * (n + 1)].apply(_angka)
                tot = b.fillna(0).sum(axis=1)
                if (tot.round(6).isin([100, 1])).mean() < 0.6:
                    break
                n += 1
            return {"awal": j, "format": "fuzzy", "n_atribut": n // 2, "tata_letak": "per_atribut",
                    "alasan": f"Kolom {index_ke_huruf(j)} dst. berisi angka persen/desimal ({n} blok × 5 kolom)."}

    # 3) jawaban angka 1-5 (Kano biasa berkode angka)
    for j in range(ncol):
        a = _angka(df.iloc[:, j].dropna())
        if len(a) and a.isin([1, 2, 3, 4, 5]).mean() >= 0.95:
            n = 0
            while j + n < ncol:
                b = _angka(df.iloc[:, j + n].dropna())
                if not (len(b) and b.isin([1, 2, 3, 4, 5]).mean() >= 0.95):
                    break
                n += 1
            if n >= 2:
                return {"awal": j, "format": "biasa", "n_atribut": n // 2, "tata_letak": "per_atribut",
                        "alasan": f"Kolom {index_ke_huruf(j)} dst. berisi kode angka 1–5 ({n} kolom). Cek arah kodenya."}
    return {"awal": 0, "format": "fuzzy", "n_atribut": 1, "tata_letak": "per_atribut",
            "alasan": "Format tidak terdeteksi otomatis. Atur manual di samping."}


# ------------------------------------------------------------------ hitung
def _matriks_jawaban(df, kolom, fmt, kode_angka):
    """Kembalikan array (n_responden, 5) untuk satu pertanyaan."""
    n = len(df)
    if fmt == "fuzzy":
        return df.iloc[:, kolom:kolom + 5].apply(_angka).fillna(0).to_numpy(dtype=float)
    v = np.zeros((n, 5))
    for i, x in enumerate(df.iloc[:, kolom].tolist()):
        k = baca_kode(x, kode_angka)
        if k is not None:
            v[i, k - 1] = 1.0
    return v


def hitung(df, awal, fmt, tata_letak, kode_list, kode_angka="1=Suka"):
    """Derajat keanggotaan A..Q untuk tiap responden x atribut + catatan data."""
    lebar = 5 if fmt == "fuzzy" else 1
    n_atr = len(kode_list)
    hasil, catatan = [], []
    for k, kode in enumerate(kode_list):
        F = _matriks_jawaban(df, posisi_kolom(k, "F", n_atr, awal, lebar, tata_letak), fmt, kode_angka)
        D = _matriks_jawaban(df, posisi_kolom(k, "D", n_atr, awal, lebar, tata_letak), fmt, kode_angka)
        sF, sD = F.sum(axis=1), D.sum(axis=1)
        if fmt == "fuzzy":
            for nama, s in (("F", sF), ("D", sD)):
                skala = np.where(s > 2, 100.0, 1.0)
                for i in np.where((s > 0) & (np.abs(s / skala - 1) > 1e-9))[0]:
                    catatan.append({"Responden": i + 1, "Atribut": kode, "Pertanyaan": nama,
                                    "Masalah": f"Total = {s[i]:g} (bukan 100%), dinormalisasi"})
        valid = (sF > 0) & (sD > 0)
        for i in np.where(~valid)[0]:
            catatan.append({"Responden": i + 1, "Atribut": kode, "Pertanyaan": "F/D",
                            "Masalah": "Jawaban kosong atau tidak dikenali, tidak dihitung"})
        Fn = np.divide(F, sF[:, None], out=np.zeros_like(F), where=sF[:, None] > 0)
        Dn = np.divide(D, sD[:, None], out=np.zeros_like(D), where=sD[:, None] > 0)
        M = Fn[:, :, None] * Dn[:, None, :]            # (n, 5, 5)
        nilai = np.zeros((len(df), 6))
        for c in range(6):
            nilai[:, c] = (M * (_IDX == c)).sum(axis=(1, 2))
        for i in np.where(valid)[0]:
            hasil.append({"Responden": i + 1, "Kode": kode, **{KATEGORI[c]: nilai[i, c] for c in range(6)}})
    return pd.DataFrame(hasil), pd.DataFrame(catatan, columns=["Responden", "Atribut", "Pertanyaan", "Masalah"])


def ringkas(per_resp, kode_list, nama_atribut, metode="rata-rata", alpha=0.4):
    """Ringkasan per atribut: nilai tiap kategori, dominan, Better, Worse."""
    if metode == "alpha-cut":
        lolos = per_resp.copy()
        for c in KATEGORI:
            lolos[c] = (per_resp[c].round(6) >= alpha).astype(int)
        tabel = lolos.groupby("Kode")[KATEGORI].sum().reindex(kode_list).fillna(0)
    else:
        tabel = per_resp.groupby("Kode")[KATEGORI].mean().reindex(kode_list).fillna(0)
    r = tabel.copy()
    r.insert(0, "Atribut", [nama_atribut.get(k, k) for k in kode_list])
    r["Dominan"] = tabel[KATEGORI].idxmax(axis=1)
    r["Kategori"] = r["Dominan"].map(NAMA_KATEGORI)
    r["Skor Dominan"] = tabel[KATEGORI].max(axis=1)
    pen = tabel["A"] + tabel["O"] + tabel["M"] + tabel["I"]
    r["Better"] = (tabel["A"] + tabel["O"]) / pen.replace(0, np.nan)
    r["Worse"] = -(tabel["O"] + tabel["M"]) / pen.replace(0, np.nan)
    r["R + Q"] = (tabel["R"] + tabel["Q"]) / (tabel[KATEGORI].sum(axis=1).replace(0, np.nan))
    r.index.name = "Kode"
    return r


def peringatan(ringkasan, metode):
    out = []
    for kode, baris in ringkasan.iterrows():
        nilai = baris[KATEGORI].astype(float).sort_values(ascending=False)
        selisih = nilai.iloc[0] - nilai.iloc[1]
        batas = 0.02 if metode == "rata-rata" else 0
        if selisih <= batas:
            out.append(f"**{kode}**: kategori teratas ({nilai.index[0]}) dan kedua ({nilai.index[1]}) "
                       f"selisihnya {'sama' if selisih == 0 else f'hanya {selisih:.4f}'}.")
        if baris["R + Q"] > 0.15:
            out.append(f"**{kode}**: R + Q = {baris['R + Q']:.3f} (tinggi). "
                       "Cek apakah responden salah paham pertanyaan negatif.")
    return out


def tabel_better_worse(ringkasan):
    t = pd.DataFrame({
        "Kano Category": ringkasan["Kategori"],
        "Better Coefficient": ringkasan["Better"].round(3),
        "Worse Coefficient": ringkasan["Worse"].round(3),
        "Interpretation": ringkasan["Dominan"].map(INTERPRETASI),
    })
    t.index.name = "Attribute"
    return t


# ------------------------------------------------------------------ grafik
def grafik_scatter(ringkasan, garis="rata-rata", judul="Fuzzy Kano"):
    x, y = ringkasan["Worse"].abs(), ringkasan["Better"]
    if garis == "rata-rata":
        bx, by = x.mean(), y.mean()
    else:
        bx = by = float(garis)
    x0, x1 = max(0, min(x.min(), bx) - 0.08), min(1, max(x.max(), bx) + 0.08)
    y0, y1 = max(0, min(y.min(), by) - 0.08), min(1, max(y.max(), by) + 0.08)
    fig, ax = plt.subplots(figsize=(9, 6.5))
    fig.patch.set_facecolor("white")
    ax.scatter(x, y, s=80, color="#162660", zorder=3)
    for kode in ringkasan.index:
        ax.annotate(kode, (x[kode], y[kode]), textcoords="offset points", xytext=(6, 5),
                    fontsize=10, fontweight="bold", color="#1A2A5A")
    ax.axvline(bx, color="#E8742A", ls="--", lw=1.2)
    ax.axhline(by, color="#E8742A", ls="--", lw=1.2)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    for tx, ty, ha, va, teks, warna in [(x0, y1, "left", "top", "Attractive", "#FBE2CF"),
                                        (x1, y1, "right", "top", "One-Dimensional", "#D0E0F0"),
                                        (x0, y0, "left", "bottom", "Indifferent", "#F1E4D1"),
                                        (x1, y0, "right", "bottom", "Must-Be", "#D0E6FD")]:
        dx = (x1 - x0) * 0.015 * (1 if ha == "left" else -1)
        dy = (y1 - y0) * 0.015 * (-1 if va == "top" else 1)
        ax.text(tx + dx, ty + dy, teks, ha=ha, va=va, fontsize=9, fontweight="bold", color="#1A2A5A",
                bbox=dict(boxstyle="round,pad=0.4", fc=warna, ec="none"))
    ax.set_xlabel("|Worse Coefficient|\n(Impact on Dissatisfaction if the Attribute Is Absent)")
    ax.set_ylabel("Better Coefficient\n(Impact on Satisfaction if the Attribute Exists)")
    ax.set_title(f"{judul} Scatter Plot: Better vs. |Worse| Coefficient", fontweight="bold", color="#1A2A5A")
    ax.grid(alpha=0.25, ls=":")
    fig.tight_layout()
    return fig, bx, by


def grafik_komposisi(ringkasan, judul="Fuzzy Kano", metode="rata-rata"):
    urutan = ["M", "O", "A", "I", "R", "Q"]
    data = ringkasan[urutan].astype(float)
    if metode == "alpha-cut":
        data = data.div(data.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(data) + 2.5))
    fig.patch.set_facecolor("white")
    label = [f"{k}  {str(ringkasan.loc[k, 'Atribut'])[:40]}" for k in data.index]
    kiri = np.zeros(len(data))
    for kat in urutan:
        ax.barh(label, data[kat].to_numpy(), left=kiri, color=WARNA[kat], edgecolor="white",
                linewidth=1.5, height=0.7, label=f"{kat} – {NAMA_KATEGORI[kat]}")
        kiri += data[kat].to_numpy()
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Rata-rata derajat keanggotaan" if metode == "rata-rata" else "Proporsi responden yang lolos α-cut")
    ax.set_title(f"Komposisi kategori {judul} per atribut", color="#1A2A5A")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False, fontsize=9)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    return fig


def fig_ke_png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight")
    return buf.getvalue()


def ke_excel(ringkasan, tabel_bw, per_resp, catatan, pengaturan):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        ringkasan.round(6).to_excel(w, sheet_name="ringkasan")
        tabel_bw.to_excel(w, sheet_name="better_worse")
        per_resp.round(6).to_excel(w, sheet_name="per_responden", index=False)
        catatan.to_excel(w, sheet_name="catatan_data", index=False)
        pd.DataFrame(list(pengaturan.items()), columns=["Pengaturan", "Nilai"]).to_excel(w, sheet_name="pengaturan", index=False)
    return buf.getvalue()
