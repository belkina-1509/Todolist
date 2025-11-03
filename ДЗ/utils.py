#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Утилиты для работы с заметками
"""

from database import (
    get_all_notes,
    add_note_to_db,
    delete_note_from_db
)


def add_note(text):
    """Добавить заметку"""
    if not text.strip():
        print("✗ Ошибка: заметка не может быть пустой")
        return False
    
    if add_note_to_db(text.strip()):
        print(f"✓ Заметка добавлена: {text.strip()}")
        return True
    else:
        print("✗ Ошибка: не удалось сохранить заметку")
        return False


def display_notes():
    """Вывести все заметки на экран"""
    notes = get_all_notes()
    
    if not notes:
        print("\n📝 Список заметок пуст")
        return
    
    print("\n📝 Список заметок:")
    print("-" * 50)
    for i, note in enumerate(notes, 1):
        print(f"{i}. {note}")
    print("-" * 50)


def delete_note(number):
    """Удалить заметку по номеру"""
    try:
        index = int(number) - 1
        notes = get_all_notes()
        
        if 0 <= index < len(notes):
            deleted_note = notes[index]
            if delete_note_from_db(index):
                print(f"✓ Заметка удалена: {deleted_note}")
                return True
            else:
                print("✗ Ошибка: не удалось удалить заметку")
                return False
        else:
            print(f"✗ Ошибка: заметка с номером {number} не найдена")
            return False
    except ValueError:
        print("✗ Ошибка: введите корректный номер заметки")
        return False

