# FUNGSI: Mengekstrak string ASCII dari file biner dan mencari pola flag.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH dan REGEX pola flag.
# 2. Jalankan: python3 strings_flag.py
import re
from pathlib import Path

FILE_PATH = "sample.bin"
REGEX = r"(flag|ctf|lks)\{[^}]+\}"

data = Path(FILE_PATH).read_bytes()
strings = re.findall(rb"[ -~]{4,}", data)
print(f"Total string: {len(strings)}")
for s in strings:
    txt = s.decode("ascii", errors="ignore")
    if re.search(REGEX, txt, re.I):
        print("MATCH:", txt)
