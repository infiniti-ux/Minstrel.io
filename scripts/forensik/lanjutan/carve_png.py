# FUNGSI: Mencari dan mengekstrak file PNG tersembunyi di dalam file biner (file carving sederhana).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti FILE_PATH.
# 2. Jalankan: python3 carve_png.py
from pathlib import Path

FILE_PATH = "dump.bin"
HEADER = b"\x89PNG\r\n\x1a\n"
FOOTER = b"IEND\xaeB`\x82"

data = Path(FILE_PATH).read_bytes()
pos = 0
idx = 0
while (start := data.find(HEADER, pos)) != -1:
    end = data.find(FOOTER, start)
    if end == -1:
        break
    end += len(FOOTER)
    out = Path(f"carved_{idx}.png")
    out.write_bytes(data[start:end])
    print(f"Disimpan: {out} ({end-start} bytes)")
    idx += 1
    pos = end
