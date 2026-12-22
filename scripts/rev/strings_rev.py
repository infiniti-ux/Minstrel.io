# FUNGSI: Mencari petunjuk string penting (password, pesan sukses/gagal) di binary.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti BIN_PATH dengan path binary.
# 2. Jalankan: python3 strings_rev.py
import re
from pathlib import Path

BIN_PATH = "chall"
KEYWORDS = ["flag", "pass", "correct", "wrong", "success", "key", "secret"]

data = Path(BIN_PATH).read_bytes()
for s in re.findall(rb"[ -~]{4,}", data):
    txt = s.decode("ascii", errors="ignore")
    if any(k in txt.lower() for k in KEYWORDS):
        print(txt)
