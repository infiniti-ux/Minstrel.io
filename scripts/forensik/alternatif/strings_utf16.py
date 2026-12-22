# FUNGSI: Alternatif mencari string UTF-16LE (sering dipakai binary Windows).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH.
# 2. Jalankan: python3 strings_utf16.py
import re
from pathlib import Path

FILE_PATH = "sample.bin"
data = Path(FILE_PATH).read_bytes()
for m in re.findall(rb"(?:[ -~]\x00){4,}", data):
    print(m.decode("utf-16le", errors="ignore"))
