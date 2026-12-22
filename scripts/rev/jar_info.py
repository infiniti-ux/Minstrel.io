# FUNGSI: Menampilkan daftar file di dalam arsip Java (.jar) secara offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti JAR_PATH dengan path file .jar.
# 2. Jalankan: python3 jar_info.py
import zipfile

JAR_PATH = "app.jar"
with zipfile.ZipFile(JAR_PATH) as z:
    for info in z.infolist():
        print(f"{info.file_size:8d}  {info.filename}")
