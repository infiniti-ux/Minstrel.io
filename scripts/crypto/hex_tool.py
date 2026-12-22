# FUNGSI: Konversi Hex ke teks/bytes dan sebaliknya secara offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti MODE ('decode' atau 'encode') dan DATA.
# 2. Jalankan: python3 hex_tool.py
MODE = "decode"
DATA = "4d696e737472656c"

if MODE == "decode":
    clean = DATA.replace(" ", "").replace("0x", "").replace(":", "")
    b = bytes.fromhex(clean)
    print("Bytes:", b)
    print("Teks :", b.decode("utf-8", errors="replace"))
else:
    print(DATA.encode().hex())
