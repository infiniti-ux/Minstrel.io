@echo off
setlocal
cd /d "%~dp0"

echo [1/2] Installing build dependency...
python -m pip install -r requirements.txt
if errorlevel 1 goto :error

echo [2/2] Building Minstrel.io.exe...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "Minstrel.io" --icon assets/icon.ico --add-data "assets/icon.ico;assets" --distpath dist --workpath build --specpath . src/minstrel_app.py
if errorlevel 1 goto :error

echo.
echo Build complete: dist\Minstrel.io.exe
echo.
pause
exit /b 0

:error
echo.
echo Build failed. Check the output above.
pause
exit /b 1
