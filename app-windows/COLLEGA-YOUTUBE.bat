@echo off
title Collega YouTube Automation
cd /d "%~dp0"
echo Installo le librerie Google (solo la prima volta)...
python -m pip install -r requirements.txt
echo.
echo Ora si apre il browser: accedi con l'account del canale ofc_aleV
echo e autorizza l'app.
python youtube_upload.py
pause
