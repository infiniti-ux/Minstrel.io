# FUNGSI: Encode dan decode teks/file Base64 secara offline (pengganti CyberChef).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti variabel MODE ('decode' atau 'encode') dan DATA di bawah.
# 2. Jalankan: python3 base64_tool.py
# 3. Lihat hasil decode/encode di terminal.
import base64

MODE = "decode"  # 'decode' atau 'encode'
DATA = "TUlOU1RSRUx7Y29udG9oX2Jhc2U2NH0="

if MODE == "decode":
    hasil = base64.b64decode(DATA)
    print("Bytes:", hasil)
    print("Teks :", hasil.decode("utf-8", errors="replace"))
else:
    print(base64.b64encode(DATA.encode()).decode())
