# FUNGSI: Mencari email, URL, dan koordinat sederhana di dalam file lokal.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH.
# 2. Jalankan: python3 strings_clue.py
import re
from pathlib import Path

FILE_PATH = "catatan.txt"
text = Path(FILE_PATH).read_text(errors="replace")
print("Email:", re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))
print("URL  :", re.findall(r"https?://[^\s"'<>]+", text))
