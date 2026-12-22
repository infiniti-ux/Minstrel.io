# FUNGSI: Decrypt Vigenere cipher dengan key tertentu.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti DATA dan KEY.
# 2. Jalankan: python3 vigenere.py
DATA = "Rijvs"
KEY = "key"

out = []
ki = 0
for ch in DATA:
    if ch.isalpha():
        base = 65 if ch.isupper() else 97
        shift = ord(KEY[ki % len(KEY)].lower()) - 97
        out.append(chr((ord(ch) - base - shift) % 26 + base))
        ki += 1
    else:
        out.append(ch)
print("".join(out))
