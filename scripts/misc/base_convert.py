# FUNGSI: Konversi bilangan antar basis (biner, oktal, desimal, heksadesimal).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti ANGKA dan FROM_BASE.
# 2. Jalankan: python3 base_convert.py
ANGKA = "255"
FROM_BASE = 10

n = int(ANGKA, FROM_BASE)
print("DEC:", n)
print("HEX:", hex(n))
print("OCT:", oct(n))
print("BIN:", bin(n))
