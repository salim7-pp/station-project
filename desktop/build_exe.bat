@echo off
chcp 65001 >nul
echo === تثبيت المكتبات ===
pip install pywebview pyinstaller
echo === بناء ملف exe ===
copy /Y ..\station.html station.html
pyinstaller --noconfirm --onefile --windowed --name StationFuel --add-data "station.html;." launcher.py
echo.
echo تم! الملف في المجلد: dist\StationFuel.exe
pause
