@echo off
chcp 65001 >nul
title Менеджер Паролей - Главное Меню

REM Активация виртуального окружения
call venv\Scripts\activate.bat

REM Проверка наличия базы данных, мастер-пароля и ключа шифрования
if not exist "passwords.db" goto first_run
if not exist ".key" goto first_run
python -c "import sqlite3; conn = sqlite3.connect('passwords.db'); cursor = conn.cursor(); cursor.execute('SELECT COUNT(*) FROM master_password'); count = cursor.fetchone()[0]; conn.close(); exit(0 if count > 0 else 1)"
if errorlevel 1 goto first_run
goto check_password

:first_run
cls
echo ========================================
echo       ПЕРВЫЙ ЗАПУСК ОБНАРУЖЕН
echo ========================================
echo.
echo Создание мастер-пароля...
python -c "from password_manager import PasswordManager; pm = PasswordManager('passwords.db'); pm.initialize_database(); pm.setup_master_password()"
echo.
echo Мастер-пароль создан! Нажмите любую клавишу для продолжения...
pause >nul
goto menu

:check_password
cls
echo ========================================
echo       ПРОВЕРКА МАСТЕР-ПАРОЛЯ
echo ========================================
echo.
python -c "from password_manager import PasswordManager; pm = PasswordManager('passwords.db'); pm.verify_master_password()"
if errorlevel 1 goto check_password
goto menu

:menu
cls
echo ========================================
echo        МЕНЕДЖЕР ПАРОЛЕЙ
echo ========================================
echo.
echo 1. ДОБАВИТЬ ПАРОЛЬ
echo 2. ПОЛУЧИТЬ ПАРОЛЬ
echo 3. ПОКАЗАТЬ ВСЕ ПАРОЛИ
echo 4. СГЕНЕРИРОВАТЬ ПАРОЛЬ
echo 5. УДАЛИТЬ ПАРОЛЬ
echo 6. СПРАВКА
echo 7. ВЫХОД
echo.
set /p choice="Выберите действие (1-7): "

if "%choice%"=="1" goto add_password
if "%choice%"=="2" goto get_password
if "%choice%"=="3" goto list_passwords
if "%choice%"=="4" goto generate_password
if "%choice%"=="5" goto delete_password
if "%choice%"=="6" goto help
if "%choice%"=="7" goto exit_program

echo Неверный выбор! Попробуйте снова.
pause
goto menu

:add_password
cls
echo ========================================
echo        ДОБАВИТЬ ПАРОЛЬ
echo ========================================
echo.
set /p name="Введите название (например, Google): "
set /p login="Введите логин: "
echo.
echo Выберите способ добавления пароля:
echo 1. Ввести пароль вручную
echo 2. Сгенерировать пароль автоматически
echo.
set /p password_choice="Ваш выбор (1 или 2): "

if "%password_choice%"=="1" goto manual_password
if "%password_choice%"=="2" goto auto_password

echo Неверный выбор! Попробуйте снова.
pause
goto add_password

:manual_password
set /p password="Введите пароль: "
python temp_script.py add "%name%" "%login%" "%password%"
pause
goto menu

:auto_password
set /p length="Введите длину пароля (по умолчанию 16): "
if "%length%"=="" set length=16
echo.
echo Настройка генерации пароля...
echo Выберите типы символов для пароля:
set /p use_upper="1. Заглавные буквы (A-Z)? (д/н): "
set /p use_lower="2. Строчные буквы (a-z)? (д/н): "
set /p use_digits="3. Цифры (0-9)? (д/н): "
set /p use_special="4. Специальные символы (!@#$%%^&*)? (д/н): "
echo.
echo Генерация и добавление пароля...
python -c "from password_manager import PasswordManager; pm = PasswordManager('passwords.db'); pm.initialize_database(); pm.setup_master_password(); pm.verify_master_password(); password = pm.generate_password(%length%, True, True, '%use_upper%' in ['д', 'да', 'y', 'yes', '1'], '%use_lower%' in ['д', 'да', 'y', 'yes', '1'], '%use_digits%' in ['д', 'да', 'y', 'yes', '1'], '%use_special%' in ['д', 'да', 'y', 'yes', '1']); pm.add_password('%name%', '%login%', password); print(f'Пароль сгенерирован и добавлен без похожих символов: {password}')"
pause
goto menu

:get_password
cls
echo ========================================
echo        ПОЛУЧИТЬ ПАРОЛЬ
echo ========================================
echo.
set /p name="Введите название: "
python temp_script.py get "%name%"
pause
goto menu

:list_passwords
cls
echo ========================================
echo        ВСЕ ПАРОЛИ
echo ========================================
echo.
python temp_script.py list
pause
goto menu

:generate_password
cls
echo ========================================
echo        ГЕНЕРАЦИЯ ПАРОЛЯ
echo ========================================
echo.
set /p length="Введите длину пароля (по умолчанию 16): "
if "%length%"=="" set length=16
python temp_script.py generate %length%
pause
goto menu

:delete_password
cls
echo ========================================
echo        УДАЛИТЬ ПАРОЛЬ
echo ========================================
echo.
set /p name="Введите название для удаления: "
python temp_script.py delete "%name%"
pause
goto menu

:help
cls
echo ========================================
echo        СПРАВКА
echo ========================================
echo.
python -c "from password_manager import PasswordManager; pm = PasswordManager('passwords.db'); pm.show_help()"
echo.
pause
goto menu

:exit_program
echo Выход из Менеджера Паролей. До свидания!
deactivate
exit /b 0
