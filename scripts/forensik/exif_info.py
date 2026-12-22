# FUNGSI: Membaca metadata EXIF dasar dari gambar JPEG/PNG offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Butuh library: pip install pillow
# 2. Ganti IMG_PATH dan jalankan: python3 exif_info.py
from PIL import Image, ExifTags

IMG_PATH = "foto.jpg"
img = Image.open(IMG_PATH)
print("Format:", img.format, "Size:", img.size, "Mode:", img.mode)
exif = img.getexif()
for tag_id, val in exif.items():
    print(f"{ExifTags.TAGS.get(tag_id, tag_id)}: {val}")
