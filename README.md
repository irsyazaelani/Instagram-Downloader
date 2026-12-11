Instagram Downloader

Aplikasi web **Instagram Downloader** berbasis Python (Flask) dengan tampilan **Light Aura** dan **ZaeCore Engine v2.4**. Dirancang untuk mengunduh Instagram Reels, video, foto resolusi asli, dan postingan carousel multi-slide dari akun publik.

## Fitur Utama
- **Reels & Video HD (MP4):** Mengambil video Reels maupun postingan feed dalam kualitas terbaik.
- **Original Photo & Carousel:** Mendukung unduhan foto tunggal (JPG) maupun seluruh slide pada postingan multi-foto/video.
- **Dual-Strategy Resolver:** Menggunakan parser *embed* publik Instagram sebagai jalur utama dan `yt-dlp` sebagai cadangan otomatis.
- **Built-in CORS Proxy & Library:** Gambar pratinjau tampil mulus tanpa blokir CORS, lengkap dengan **Saved Downloads Library**.

## Struktur File
```text
Instagram-Downloader/
├── index.html                  # Halaman utama (UI Light Aura & logo 3D)
├── server.py                   # Backend Flask dual-strategy & CORS proxy
├── instagram-downloader.js     # Logika frontend untuk Reels, Photo & Carousel
├── theme-ui.js                 # Panel info engine, log aktivitas & notifikasi
├── requirements.txt            # Dependensi Python
└── vercel.json                 # Konfigurasi routing deployment Vercel
```

## Cara Menjalankan di Lokal (Laptop / PC)
1. **Pastikan Python 3.9+ sudah terpasang** di komputer kamu.
2. **Clone atau ekstrak project ini**, lalu masuk ke folder project:
   ```bash
   git clone [https://github.com/irsyazaelani/Instagram-Downloader.git](https://github.com/irsyazaelani/Instagram-Downloader.git)
   cd Instagram-Downloader
   ```
3. **Install library yang dibutuhkan:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan server lokal:**
   ```bash
   python server.py
   ```
5. **Buka di browser:** Kunjungi `http://127.0.0.1:5000`.

## Cara Deploy ke Vercel
1. **Pastikan semua file berada di root repository** GitHub (bukan di dalam subfolder).
2. Buka [vercel.com](https://vercel.com) → **Add New...** → **Project**.
3. Pilih repository **Instagram-Downloader** lalu klik **Deploy**.
4. Setelah status **Ready**, aplikasi langsung bisa digunakan melalui URL Vercel kamu.

## Cara Menggunakan
1. Pastikan postingan Instagram berasal dari **akun publik** (bukan akun *private*).
2. Salin tautan postingan (`instagram.com/reel/...` atau `instagram.com/p/...`).
3. Tempel link pada kolom input di bagian bawah halaman, lalu tekan **Enter** atau klik tombol panah.
4. Pilih kualitas video/foto atau slide yang ingin disimpan, lalu klik **Download File**.
