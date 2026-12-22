# FUNGSI: Mengecek magic bytes (header file) untuk mengetahui tipe file asli.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH dengan path file yang ingin dicek.
# 2. Jalankan: python3 magic_bytes.py
from pathlib import Path

FILE_PATH = "sample.bin"
MAGICS = {
    b"\x89PNG\r\n\x1a\n": "PNG image",
    b"\xff\xd8\xff": "JPEG image",
    b"GIF87a": "GIF87a image",
    b"GIF89a": "GIF89a image",
    b"%PDF": "PDF document",
    b"PK\x03\x04": "ZIP / DOCX / XLSX / JAR",
    b"\x7fELF": "ELF binary",
    b"MZ": "Windows PE / EXE",
    b"RIFF": "WAV / AVI / WEBP",
}

data = Path(FILE_PATH).read_bytes()[:16]
print("Header hex:", data.hex(" "))
for sig, desc in MAGICS.items():
    if data.startswith(sig):
        print("Terdeteksi:", desc)
        break
else:
    print("Magic bytes tidak ada di daftar standar.")
