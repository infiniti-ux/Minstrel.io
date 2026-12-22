# Minstrel.io

Aplikasi desktop Windows untuk **antarmuka workspace CTF Jeopardy** dengan desain dashboard modern, dark glass-inspired surfaces, ambient dark palette, dan aksen radium green.

> Batasan sengaja: proyek ini hanya berisi shell/interface. Tidak ada solver, flag checker, exploit runner, atau logika pemecahan soal. Item challenge pada halaman Solver adalah preview contoh untuk desain.

## Hasil utama

- `dist/Minstrel.io.exe` — aplikasi Windows yang siap dijalankan.
- `src/minstrel_app.py` — source code antarmuka Python + Tkinter.
- `assets/icon.ico` — ikon aplikasi.
- `assets/minstrel.manifest` — manifest Windows PerMonitorV2.
- `assets/version.txt` — version resource executable.

## Fitur antarmuka

- Redesain UI modern dengan hero, kartu navigasi, spacing yang lebih lega, dan visual orbital.
- Overview sederhana tanpa statistik palsu, active queue, atau total score.
- Navigasi Overview, Solver, dan Settings.
- Halaman Solver dengan preview challenge, pencarian, filter kategori, scrollable list, dan detail item.
- **Fullscreen native Windows** melalui tombol Fullscreen atau shortcut **F11**; tekan Escape untuk keluar.
- Jendela dapat di-resize secara manual.
- High-DPI awareness **PerMonitorV2** agar teks dan UI tetap tajam pada scaling Windows.
- Default ukuran menyesuaikan layar, dengan target **1920×1080** pada display yang mendukung.
- Settings menyediakan preset 1920×1080, 1600×900, 1366×768, dan 1280×720, serta ukuran custom.
- Tombol **Use screen size** untuk menyesuaikan jendela dengan layar.
- Session notes, quick access, dan label status yang tidak perlu telah dihapus.
- Palette near-black dengan accent `#B8FF3D`.

## Menjalankan dari source

Python 3 dengan Tkinter diperlukan. Pada Windows, Tkinter biasanya sudah termasuk dalam instalasi Python resmi.

```bash
python src/minstrel_app.py
```

## Membangun ulang `.exe`

Dari folder proyek:

```bat
build_windows.bat
```

Atau jalankan perintah berikut secara manual:

```bat
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "Minstrel.io" --icon assets/icon.ico --manifest assets/minstrel.manifest --version-file assets/version.txt --add-data "assets/icon.ico;assets" --distpath dist --workpath build --specpath . src/minstrel_app.py
```

Hasil build berada di:

```text
dist/Minstrel.io.exe
```

## Struktur

```text
.
├── assets/
│   ├── icon.ico
│   ├── minstrel.manifest
│   └── version.txt
├── src/
│   └── minstrel_app.py
├── build/                 # file sementara PyInstaller
├── dist/
│   └── Minstrel.io.exe
├── build_windows.bat
├── requirements.txt
└── README.md
```

## Catatan pengembangan

Halaman Solver hanya menyiapkan ruang untuk modul yang akan Anda tambahkan sendiri. Logika pemecahan sengaja tidak dimasukkan ke dalam build ini.
