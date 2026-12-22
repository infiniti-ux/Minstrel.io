# FUNGSI: Dekripsi RSA dasar jika p, q, e, c diketahui.
# YANG HARUS KAMU LAKUKAN:
# 1. Isi nilai n (atau p & q), e, dan c.
# 2. Jalankan: python3 rsa_basic.py
p = 61
q = 53
e = 17
c = 2790

n = p * q
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
m = pow(c, d, n)
print("m (int):", m)
try:
    b = m.to_bytes((m.bit_length() + 7) // 8, "big")
    print("m (txt):", b.decode("utf-8", errors="replace"))
except Exception:
    pass
