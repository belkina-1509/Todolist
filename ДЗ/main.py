#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Главный модуль приложения - точка входа
"""

from utils import add_note, display_notes, delete_note
from database import get_all_notes


def show_menu():
    """Показать главное меню"""
    print("\n" + "=" * 50)
    print("МЕНЕДЖЕР ЗАМЕТОК")
    print("=" * 50)
    print("1. Добавить заметку")
    print("2. Вывести все заметки")
    print("3. Удалить заметку")
    print("4. Выход")
    print("=" * 50)


def main():
    """Главная функция приложения"""
    while True:
        show_menu()
        choice = input("\nВыберите действие (1-4): ").strip()
        
        if choice == "1":
            text = input("Введите текст заметки: ")
            add_note(text)
        
        elif choice == "2":
            display_notes()
        
        elif choice == "3":
            display_notes()
            notes = get_all_notes()
            if notes:
                number = input("\nВведите номер заметки для удаления: ").strip()
                delete_note(number)
        
        elif choice == "4":
            print("\nДо свидания!")
            break
        
        else:
            print("\n✗ Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    main()

