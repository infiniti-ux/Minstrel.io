# FUNGSI: XOR data dengan key berulang (repeating-key XOR).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti DATA_HEX dan KEY.
# 2. Jalankan: python3 xor_repeating.py
DATA_HEX = "0d00071e121705"
KEY = b"key"

data = bytes.fromhex(DATA_HEX)
out = bytes(data[i] ^ KEY[i % len(KEY)] for i in range(len(data)))
print("Bytes:", out)
print("Teks :", out.decode("utf-8", errors="replace"))
