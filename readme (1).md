# Aplikasi Daftar Tugas Harian (To-Do List) Berbasis Session State

Aplikasi web interaktif sederhana untuk mencatat dan mengelola daftar tugas harian menggunakan **Python** dan **Streamlit** dengan manajemen state berbasis `st.session_state`.

## Fitur Utama

- **Penyimpanan Session State (`st.session_state`)**: Menjaga daftar tugas tetap tersimpan selama sesi browser aktif tanpa memerlukan konfigurasi database eksternal.
- **Tambah, Edit, & Hapus Tugas**: Kelola nama tugas, kategori (`Pekerjaan`, `Belajar`, `Pribadi`, `Kesehatan`, `Lainnya`), tingkat prioritas (`Tinggi`, `Sedang`, `Rendah`), serta catatan tambahan.
- **Pelacakan Progres Harian**: Menampilkan metrik jumlah total tugas, tugas selesai, belum selesai, dan progress bar secara real-time.
- **Filter & Pengurutan**: Cari tugas berdasarkan kata kunci atau saring berdasarkan status, kategori, dan prioritas.
- **Aksi Cepat & Ekspor**: Tandai semua tugas selesai, bersihkan tugas yang sudah selesai, reset sesi, serta unduh daftar tugas dalam format **CSV** atau **JSON**.

## Struktur Proyek

```text
.
├── app.py              # Kode utama aplikasi Streamlit
├── requirements.txt    # Daftar dependensi Python
└── README.md           # Dokumentasi proyek
```

## Cara Menjalankan Secara Lokal

1. **Clone repositori** (atau unduh file proyek ini):
   ```bash
   git clone https://github.com/username-anda/todo-session-state.git
   cd todo-session-state
   ```

2. **Buat dan aktifkan virtual environment** (opsional, disarankan):
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Instal dependensi**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Jalankan aplikasi Streamlit**:
   ```bash
   streamlit run app.py
   ```

5. Buka browser pada alamat lokal yang ditampilkan di terminal (biasanya `http://localhost:8501`).

## Catatan Tentang Session State

Karena aplikasi ini menggunakan `st.session_state`, data tugas disimpan di memori sesi aktif pengguna. Jika tab browser ditutup atau halaman di-refresh penuh, data sesi akan kembali ke kondisi awal. Gunakan tombol **Unduh CSV** atau **Unduh JSON** di sidebar apabila Anda ingin menyimpan cadangan daftar tugas.
