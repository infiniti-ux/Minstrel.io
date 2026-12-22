# Minstrel.io

Aplikasi desktop Windows untuk mencatat dan melacak soal **CTF Jeopardy**. Satu antarmuka web (HTML, CSS, JavaScript) di dalam jendela native memakai [pywebview](https://pywebview.flowrl.com/) dan Microsoft Edge WebView2 yang sudah ada di Windows 10/11.

> Batasan sengaja: tidak ada solver, flag checker, exploit runner, atau logika pemecahan soal.

## Fitur

- Tambah, ubah, hapus, dan tandai selesai soal (nama, kategori, tingkat, poin, deskripsi).
- Catatan per soal yang tersimpan otomatis.
- Pencarian, filter kategori, dan filter status.
- Ekspor dan impor JSON.
- Tema terang, gelap, atau mengikuti sistem.
- Preset ukuran jendela, ukuran custom, maximize, dan fullscreen.
- Berjalan offline: font dan ikon sudah disertakan.

| Shortcut | Aksi |
| --- | --- |
| `/` atau `Ctrl+K` | Cari |
| `N` | Soal baru |
| `↑` `↓` | Pindah di daftar soal |
| `F11` | Fullscreen |
| `Esc` | Tutup dialog atau keluar fullscreen |

Data disimpan di `%APPDATA%\Minstrel.io\data.json`. Enam soal contoh muncul saat pertama kali dibuka dan bisa dihapus.

## Menjalankan dari source

Perlu Python 3.11 atau lebih baru.

```bat
python -m pip install -r requirements.txt
python app.py
```

`python app.py --debug` membuka developer tools.

Untuk mengerjakan tampilan saja, sajikan folder `web` lalu buka di browser (data disimpan di browser itu):

```bash
python -m http.server 8080 --directory web
```

## Membuat `.exe`

Jalankan `build_windows.bat`. Hasilnya `dist\Minstrel.io.exe`.

Setiap push juga di-build dan dites di GitHub Actions; file `.exe` bisa diunduh dari halaman run tersebut.

## Struktur

```text
app.py               jendela desktop dan penyimpanan data
web/                 antarmuka (index.html, app.css, app.js, particles.js)
assets/              logo, ikon, manifest, dan info versi Windows
Minstrel.io.spec     konfigurasi PyInstaller
```

## Lisensi pihak ketiga

- [Google Sans Flex](https://github.com/googlefonts/googlesans-flex): SIL Open Font License 1.1 (`web/fonts/OFL.txt`).
- [Material Symbols](https://github.com/google/material-design-icons): Apache License 2.0.
