# Web Fuzzy Kano – Lab IIKK

Aplikasi web (Streamlit) untuk mengolah kuesioner **Kano biasa** dan **Fuzzy Kano**:
upload Excel → cek data → kategori dominan → Better–Worse → scatter plot → unduh hasil.

Hasilnya sama dengan template Python, template R, dan Excel manual
(data RTE 445 responden = Table 9 di paper).

## Isi folder

| File | Fungsi |
|---|---|
| `app.py` | Tampilan web (jangan dipindah) |
| `fuzzykano.py` | Mesin perhitungan |
| `requirements.txt` | Daftar paket Python |
| `.streamlit/config.toml` | Warna tema Lab IIKK (folder ini tersembunyi di Windows/Mac, jangan dihapus) |
| `assets/` | Logo dan maskot |

## A. Menjalankan di laptop

1. Install Python 3.10 atau lebih baru (python.org). Saat install, centang **Add Python to PATH**.
2. Ekstrak folder ini, misalnya ke `Desktop\web_fuzzy_kano`.
3. Buka **Command Prompt** di folder itu (di File Explorer, ketik `cmd` di kolom alamat lalu Enter).
4. Install paket (sekali saja):
   ```
   pip install -r requirements.txt
   ```
5. Jalankan:
   ```
   streamlit run app.py
   ```
   Browser terbuka otomatis di `http://localhost:8501`. Untuk berhenti, tekan `Ctrl + C` di Command Prompt.

## B. Online gratis (Streamlit Community Cloud)

1. Buat akun di **github.com**, lalu klik **New repository** → beri nama, misalnya `web-fuzzy-kano` → **Create**.
2. Klik **uploading an existing file**, lalu seret **semua isi folder ini** (termasuk folder `.streamlit` dan `assets`) → **Commit changes**.
   Kalau folder `.streamlit` tidak ikut terseret, buat file baru di GitHub bernama `.streamlit/config.toml` lalu salin isinya.
3. Buka **share.streamlit.io** → login dengan akun GitHub → **Create app** → pilih repository tadi, branch `main`, file `app.py` → **Deploy**.
4. Tunggu 2–5 menit. Link aplikasi (…streamlit.app) bisa dibagikan ke peserta.

Catatan: di versi online, file yang di-upload diproses di server Streamlit. **Hapus data pribadi** (nama, nomor HP) sebelum upload.

## C. Cara pakai aplikasi

1. **Upload** file `.xlsx` atau `.csv` di panel kiri. Satu baris = satu responden, judul kolom di baris 1.
2. Cek **Pengaturan data** (diisi otomatis):
   - Kolom awal jawaban Kano (RTE: `L`, YIA: `H`)
   - Format: `fuzzy` (5 kolom persen per pertanyaan, contoh RTE) atau `biasa` (1 kolom per pertanyaan, contoh YIA)
   - Urutan kolom: F1 D1 F2 D2 … atau semua F dulu
   - Jumlah atribut
3. Tab **① Cek data**: pastikan *Sel tidak dikenali* = 0% dan judul kolom F/D sesuai atribut.
4. Tab **② Atribut**: isi kode dan nama atribut (ada preset RTE dan YIA).
5. Tab **③ Hasil** dan **④ Grafik**: tabel kategori, Better–Worse, scatter plot, komposisi.
6. Tab **⑤ Unduh**: Excel hasil dan gambar PNG.

Metode bisa dipilih di panel kiri: **rata-rata derajat keanggotaan** (seperti paper RTE) atau **α-cut** (Lee & Huang).

## Masalah umum

| Pesan | Solusi |
|---|---|
| `pip` atau `streamlit` tidak dikenali | Install ulang Python dengan centang *Add Python to PATH*, lalu buka Command Prompt baru |
| “Data hanya punya … kolom” | Kurangi jumlah atribut, atau cek kolom awal dan format |
| Sel tidak dikenali tinggi | Kolom awal atau format salah; cek tabel *Kolom yang dipakai tiap atribut* |
| Tampilan tidak berwarna krem/navy | Folder `.streamlit` belum ikut ter-upload |
