# -*- mode: python ; coding: utf-8 -*-
# Build with: python -m PyInstaller --noconfirm --clean Minstrel.io.spec

a = Analysis(
    ['app.py'],
    datas=[('web', 'web'), ('assets/icon.ico', 'assets')],
    excludes=['tkinter'],
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='Minstrel.io',
    console=False,
    upx=False,  # UPX-packed executables are often flagged by antivirus tools
    icon='assets/icon.ico',
    version='assets/version.txt',
    manifest='assets/minstrel.manifest',
)
