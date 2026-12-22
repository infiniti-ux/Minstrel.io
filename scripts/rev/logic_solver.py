# FUNGSI: Template membalik logika sederhana (XOR loop, shift, compare array).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti TARGET dengan array angka hasil decompile.
# 2. Sesuaikan rumus kebalikannya di dalam loop.
# 3. Jalankan: python3 logic_solver.py
TARGET = [0x6f, 0x62, 0x67, 0x6d]
KEY = 0x05

res = "".join(chr(x ^ KEY) for x in TARGET)
print("Hasil:", res)
