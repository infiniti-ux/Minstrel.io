# FUNGSI: Decode Base64 berlapis (berulang kali) sampai tidak bisa lagi.
# YANG HARUS KAMU LAKUKAN:
# 1. Tempel string ke DATA.
# 2. Jalankan: python3 base64_multi.py
import base64

DATA = "VDFWUVIxRlM="
cur = DATA.encode()
for i in range(1, 20):
    try:
        nxt = base64.b64decode(cur, validate=True)
        print(f"Layer {i}: {nxt.decode('utf-8', errors='replace')}")
        cur = nxt
    except Exception:
        print(f"Berhenti di layer {i-1}.")
        break
