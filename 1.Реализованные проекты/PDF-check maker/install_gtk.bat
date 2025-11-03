@echo off
chcp 65001 >nul
echo ================================================
echo     Установка GTK+ для WeasyPrint на Windows
echo ================================================
echo.
echo ⚠️  НЕОБХОДИМО УСТАНОВИТЬ GTK+ Runtime
echo.

echo Получите GTK+ для Windows:
echo.
echo Вариант 1 (Рекомендуется):
echo   Скачайте и установите из: 
echo   https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer
echo.
echo   Или скачайте напрямую:
echo   https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer/releases
echo.

echo Вариант 2 (Через Conda):
echo   conda install -c conda-forge weasyprint
echo.

echo Вариант 3 (Через msys2):
echo   pacman -S mingw-w64-x86_64-gtk3
echo.

echo ================================================
echo После установки GTK+ запустите:
echo   python pdf_generator.py
echo ================================================
echo.

pause

