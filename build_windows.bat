@echo off
setlocal
cd /d "%~dp0"

python -m pip install -r requirements.txt
if errorlevel 1 goto :error
python -m PyInstaller --noconfirm --clean Minstrel.io.spec
if errorlevel 1 goto :error

echo.
echo Build complete: dist\Minstrel.io.exe
pause
exit /b 0

:error
echo.
echo Build failed. Check the output above.
pause
exit /b 1
