@echo off
title YouTube Automation
cd /d "%~dp0"
where python >nul 2>nul
if %errorlevel%==0 (
  python app.py
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    py app.py
  ) else (
    echo Python non trovato. Installalo da https://www.python.org/downloads/
    echo Durante l'installazione spunta "Add python.exe to PATH".
    pause
  )
)
