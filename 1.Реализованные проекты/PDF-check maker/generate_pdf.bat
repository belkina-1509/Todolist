@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
set G_MESSAGES_DEBUG=0
set GTK_DEBUG=no-css-cache
echo ================================================
echo     PDF Генератор - Запуск
echo ================================================
echo.

cd /d "%~dp0"

python pdf_generator.py 2>nul

pause

