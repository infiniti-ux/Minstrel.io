# FUNGSI: Encode dan decode URL string secara offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti MODE ('decode' atau 'encode') dan DATA.
# 2. Jalankan: python3 url_codec.py
from urllib.parse import quote, unquote

MODE = "decode"
DATA = "hello%20world%21"

print(unquote(DATA) if MODE == "decode" else quote(DATA))
