# FUNGSI: Mengidentifikasi kemungkinan jenis hash secara offline berdasarkan panjang & format.
# YANG HARUS KAMU LAKUKAN:
# 1. Tempel string hash ke variabel HASH_STR.
# 2. Jalankan: python3 hash_identify.py
import re

HASH_STR = "5d41402abc4b2a76b9719d911017c592"
h = HASH_STR.strip()

if h.startswith(("$2a$", "$2b$", "$2y$")):
    print("Kemungkinan: bcrypt")
elif re.fullmatch(r"[0-9a-fA-F]+", h):
    mapping = {32: "MD5 / NTLM", 40: "SHA-1", 56: "SHA-224", 64: "SHA-256", 96: "SHA-384", 128: "SHA-512"}
    print("Panjang:", len(h), "-> Kemungkinan:", mapping.get(len(h), "Tidak dikenal"))
else:
    print("Format tidak dikenal sebagai hash hex standar.")
