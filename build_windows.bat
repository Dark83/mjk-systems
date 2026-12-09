@echo off
REM ===== AH System v2 - One-click Windows build =====
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
echo Building AH_System.exe ...
pyinstaller --noconfirm --clean --onefile --windowed --name "AH_System" ^
  --add-data "src\assets;assets" ^
  --collect-all PyQt5 --collect-all matplotlib --collect-all fitz ^
  --collect-submodules pandas --collect-submodules openpyxl src\main.py
echo.
echo Done. Find your exe in:  dist\AH_System.exe
pause
