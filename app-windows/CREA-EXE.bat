@echo off
title Crea YouTubeAutomation.exe
cd /d "%~dp0"
echo Installo PyInstaller (solo la prima volta)...
python -m pip install --upgrade pyinstaller
echo Creo l'eseguibile Windows...
python -m PyInstaller --onefile --windowed --name YouTubeAutomation app.py
echo.
echo Fatto: trovi YouTubeAutomation.exe nella cartella dist
pause
