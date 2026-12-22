# FUNGSI: Mengekstrak koordinat GPS dari metadata EXIF foto (offline).
# YANG HARUS KAMU LAKUKAN:
# 1. Butuh library: pip install pillow
# 2. Ganti IMG_PATH dan jalankan: python3 exif_gps.py
from PIL import Image, ExifTags

IMG_PATH = "foto.jpg"
img = Image.open(IMG_PATH)
exif = img.getexif()
gps = exif.get_ifd(0x8825) if hasattr(exif, "get_ifd") else {}
if not gps:
    print("Tidak ada metadata GPS di foto ini.")
else:
    for k, v in gps.items():
        print(f"{ExifTags.GPSTAGS.get(k, k)}: {v}")
