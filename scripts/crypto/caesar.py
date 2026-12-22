# FUNGSI: Brute force semua 26 pergeseran Caesar cipher.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti variabel DATA dengan ciphertext.
# 2. Jalankan: python3 caesar.py dan cari baris yang terbaca.
DATA = "Plqvwuho"

for shift in range(26):
    out = []
    for ch in DATA:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 - shift) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 - shift) % 26 + 65))
        else:
            out.append(ch)
    print(f"shift={shift:2d}: {''.join(out)}")
