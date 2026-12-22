# FUNGSI: Ekstraksi bit LSB (Least Significant Bit) dari gambar PNG untuk analisis steganografi.
# YANG HARUS KAMU LAKUKAN:
# 1. Butuh library: pip install pillow
# 2. Ganti IMG_PATH dan jalankan: python3 lsb_extract.py
from PIL import Image

IMG_PATH = "steg.png"
img = Image.open(IMG_PATH).convert("RGB")
bits = []
for r, g, b in img.getdata():
    bits.extend([r & 1, g & 1, b & 1])
out = bytearray()
for i in range(0, len(bits) - 7, 8):
    byte = 0
    for j in range(8):
        byte = (byte << 1) | bits[i + j]
    out.append(byte)
print(out[:200].decode("ascii", errors="replace"))
