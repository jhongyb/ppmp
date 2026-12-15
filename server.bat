@echo off
title BAGUMBAYAN PROJECT PROCUREMENT MANAGEMENT PLAN
cd /d "%~dp0"

if not exist "env\Scripts\activate.bat" (
    echo Virtual environment not found at "env\Scripts\activate.bat".
    pause
    exit /b 1
)

call "env\Scripts\activate.bat"
python manage.py runserver

pause