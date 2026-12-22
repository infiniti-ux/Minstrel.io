# FUNGSI: Konversi angka ASCII (dec/bin/oct/hex) ke teks dan sebaliknya.
# YANG HARUS KAMU LAKUKAN:
# 1. Isi DATA dengan daftar kode ASCII dipisah spasi.
# 2. Ganti BASE (10=dec, 2=bin, 8=oct, 16=hex).
# 3. Jalankan: python3 ascii_convert.py
DATA = "77 105 110 115 116 114 101 108"
BASE = 10

print("".join(chr(int(x, BASE)) for x in DATA.split()))
