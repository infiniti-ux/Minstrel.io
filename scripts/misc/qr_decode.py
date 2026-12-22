# FUNGSI: Decode QR Code atau barcode dari file gambar secara offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Butuh library: pip install pillow pyzbar
# 2. Ganti IMG_PATH dan jalankan: python3 qr_decode.py
from PIL import Image
from pyzbar.pyzbar import decode

IMG_PATH = "qr.png"
for obj in decode(Image.open(IMG_PATH)):
    print(obj.type, "->", obj.data.decode("utf-8", errors="replace"))
