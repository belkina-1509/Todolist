#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для работы с базой данных заметок (JSON-файл)
"""

import json
import os


DB_FILE = "notes.json"


def load_notes():
    """Загрузить заметки из JSON-файла"""
    if not os.path.exists(DB_FILE):
        return []
    
    try:
        with open(DB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        # Если файл поврежден, возвращаем пустой список
        return []


def save_notes(notes):
    """Сохранить заметки в JSON-файл"""
    try:
        with open(DB_FILE, 'w', encoding='utf-8') as f:
            json.dump(notes, f, ensure_ascii=False, indent=2)
        return True
    except IOError:
        return False


def get_all_notes():
    """Получить все заметки"""
    return load_notes()


def add_note_to_db(note_text):
    """Добавить заметку в базу данных"""
    notes = load_notes()
    notes.append(note_text.strip())
    return save_notes(notes)


def delete_note_from_db(index):
    """Удалить заметку из базы данных по индексу"""
    notes = load_notes()
    if 0 <= index < len(notes):
        notes.pop(index)
        return save_notes(notes)
    return False

