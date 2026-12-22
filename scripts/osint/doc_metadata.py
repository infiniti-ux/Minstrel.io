# FUNGSI: Membaca metadata dokumen Office (DOCX/XLSX/PPTX) offline.
# YANG HARUS KAMU LAKUKAN:
# 1. Ganti DOC_PATH dengan file .docx/.xlsx/.pptx.
# 2. Jalankan: python3 doc_metadata.py
import zipfile, xml.etree.ElementTree as ET

DOC_PATH = "dokumen.docx"
with zipfile.ZipFile(DOC_PATH) as z:
    if "docProps/core.xml" in z.namelist():
        root = ET.fromstring(z.read("docProps/core.xml"))
        for el in root:
            tag = el.tag.split("}")[-1]
            if el.text:
                print(f"{tag}: {el.text}")
    else:
        print("core.xml tidak ditemukan.")
