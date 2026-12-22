# FUNGSI: Menganalisis file log teks (statistik IP, status code, pencarian kata kunci).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti LOG_PATH dan KEYWORD.
# 2. Jalankan: python3 log_analyzer.py
import re
from collections import Counter
from pathlib import Path

LOG_PATH = "access.log"
KEYWORD = "admin"

lines = Path(LOG_PATH).read_text(errors="replace").splitlines()
ips = Counter(m.group(0) for l in lines if (m := re.search(r"\d+\.\d+\.\d+\.\d+", l)))
print("Top 10 IP:", ips.most_common(10))
print(f"Baris mengandung '{KEYWORD}':")
for i, l in enumerate(lines, 1):
    if KEYWORD.lower() in l.lower():
        print(f"  [{i}] {l[:120]}")
