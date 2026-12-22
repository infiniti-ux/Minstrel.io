# FUNGSI: Encode/decode ROT13 untuk huruf A-Z dan a-z.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti variabel DATA.
# 2. Jalankan: python3 rot13.py
import codecs

DATA = "Zvafgery"
print(codecs.decode(DATA, "rot_13"))
