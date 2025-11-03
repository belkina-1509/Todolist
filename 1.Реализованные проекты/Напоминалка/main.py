#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный файл для запуска приложения-напоминалки
"""

import sys
import os
import tkinter as tk
from tkinter import messagebox

# Добавляем текущую директорию в путь для импорта модулей
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Проверяем и исправляем проблемы с виртуальным окружением
def fix_virtual_env_issues():
    """Исправляет проблемы с несуществующими виртуальными окружениями"""
    venv_path = os.environ.get('VIRTUAL_ENV')
    if venv_path and not os.path.exists(venv_path):
        print(f"Предупреждение: Виртуальное окружение {venv_path} не найдено.")
        print("Используется системный Python.")
        # Очищаем переменную окружения
        if 'VIRTUAL_ENV' in os.environ:
            del os.environ['VIRTUAL_ENV']

try:
    from reminder_app import ReminderApp
    from database import ReminderDatabase
    from notifications import NotificationManager
except ImportError as e:
    print(f"Ошибка импорта модулей: {e}")
    print("Убедитесь, что все файлы находятся в одной директории:")
    print("- reminder_app.py")
    print("- database.py") 
    print("- notifications.py")
    print("- main.py")
    input("Нажмите Enter для выхода...")
    sys.exit(1)

def check_dependencies():
    """Проверяет наличие необходимых зависимостей"""
    try:
        from plyer import notification
        return True
    except ImportError:
        return False

def main():
    """Главная функция приложения"""
    print("Запуск приложения-напоминалки...")
    
    # Исправляем проблемы с виртуальным окружением
    fix_virtual_env_issues()
    
    # Проверяем зависимости
    if not check_dependencies():
        print("ОШИБКА: Не установлена библиотека plyer!")
        print("Установите её командой: pip install plyer")
        input("Нажмите Enter для выхода...")
        return
    
    try:
        # Создаем и запускаем приложение
        app = ReminderApp()
        print("Приложение запущено успешно!")
        app.run()
        
    except Exception as e:
        print(f"Ошибка при запуске приложения: {e}")
        messagebox.showerror("Ошибка", f"Не удалось запустить приложение:\n{str(e)}")
        input("Нажмите Enter для выхода...")

if __name__ == "__main__":
    main()
