# FUNGSI: Mencari pola flag atau teks tertentu di file teks menggunakan regex.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH dan PATTERN.
# 2. Jalankan: python3 regex_flag.py
import re
from pathlib import Path

FILE_PATH = "output.txt"
PATTERN = r"[A-Za-z0-9_]+\{[^}]+\}"

text = Path(FILE_PATH).read_text(errors="replace")
for m in re.findall(PATTERN, text):
    print("MATCH:", m)
