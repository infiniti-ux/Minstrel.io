# FUNGSI: Alternatif Base64 untuk format URL-safe (- dan _) atau tanpa padding (=).
# YANG HARUS KAMU LAKUKAN:
# 1. Tempel string Base64 URL-safe ke variabel DATA.
# 2. Jalankan: python3 base64_urlsafe.py
import base64

DATA = "TUlOU1RSRUx7dXJsc2FmZX0"
pad = "=" * (-len(DATA) % 4)
print(base64.urlsafe_b64decode(DATA + pad).decode("utf-8", errors="replace"))
