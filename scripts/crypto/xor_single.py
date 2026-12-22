# FUNGSI: Brute force XOR single-byte (0x00 - 0xFF) untuk mencari teks terbaca.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti DATA_HEX dengan ciphertext dalam format hex.
# 2. Jalankan: python3 xor_single.py
DATA_HEX = "1c383f222523343d"
data = bytes.fromhex(DATA_HEX)

for k in range(256):
    dec = bytes(b ^ k for b in data)
    if all(32 <= c < 127 for c in dec):
        print(f"key=0x{k:02x} ({k:3d}): {dec.decode()}")
