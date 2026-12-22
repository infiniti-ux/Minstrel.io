# FUNGSI: Konversi koordinat DMS (Derajat, Menit, Detik) ke format Desimal.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti nilai D, M, S, dan REF ('N'/'S'/'E'/'W').
# 2. Jalankan: python3 dms_to_decimal.py
def dms_to_dec(d, m, s, ref):
    val = float(d) + float(m) / 60.0 + float(s) / 3600.0
    if ref.upper() in ("S", "W"):
        val = -val
    return val

print("Lat:", dms_to_dec(7, 9, 25.0, "S"))
print("Lon:", dms_to_dec(112, 39, 10.0, "E"))
