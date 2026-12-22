# FUNGSI: Menampilkan informasi header & bytecode disassembly dari file Python (.pyc).
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti PYC_PATH dengan path file .pyc.
# 2. Jalankan: python3 pyc_info.py
import dis, marshal
from pathlib import Path

PYC_PATH = "script.pyc"
data = Path(PYC_PATH).read_bytes()
print("Magic:", data[:4].hex())
code = marshal.loads(data[16:])
dis.dis(code)
