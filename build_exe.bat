@echo off
cd /d "%~dp0"
venv\Scripts\python.exe -m pip install pyinstaller
if errorlevel 1 goto end
venv\Scripts\python.exe -m PyInstaller --noconfirm --windowed --name SafeView --collect-all nudenet --collect-all open_clip safeview.py
if errorlevel 1 goto end
echo.
echo DONE. Your app is in dist\SafeView
:end
pause
