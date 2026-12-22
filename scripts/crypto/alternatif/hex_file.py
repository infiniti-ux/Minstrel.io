# FUNGSI: Alternatif membaca file hex dump atau menulis bytes dari string hex ke file.
# YANG HARUS KAMU LAKUKAN:
# 1. Isi PATH_FILE dengan lokasi file berisi hex.
# 2. Jalankan: python3 hex_file.py
from pathlib import Path

PATH_FILE = "input.txt"
raw = Path(PATH_FILE).read_text().strip()
clean = "".join(c for c in raw if c in "0123456789abcdefABCDEF")
print(bytes.fromhex(clean).decode("utf-8", errors="replace"))
