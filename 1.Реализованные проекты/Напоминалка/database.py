#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для работы с базой данных SQLite3 для напоминаний
"""

import sqlite3
import datetime
from typing import List, Dict, Optional
from enum import Enum

class ReminderStatus(Enum):
    """Статусы напоминаний"""
    PENDING = "Ожидает"
    COMPLETED = "Готово"
    OVERDUE = "Просрочено"
    CANCELLED = "Отменено"
    SNOOZED = "Отложено"

class RepeatType(Enum):
    """Типы повторения"""
    HOURLY = "Каждый час"
    DAILY = "Каждый день"
    WEEKLY = "Каждую неделю"

class ReminderDatabase:
    """Класс для работы с базой данных напоминаний"""
    
    def __init__(self, db_path: str = "reminders.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализирует базу данных и создает таблицы"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Создаем таблицу напоминаний
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    trigger_datetime TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Ожидает',
                    created_at TEXT NOT NULL,
                    is_recurring BOOLEAN DEFAULT 0,
                    recurrence_type TEXT,
                    next_trigger TEXT
                )
            ''')
            
            conn.commit()
    
    def add_reminder(self, title: str, description: str, trigger_datetime: datetime.datetime,
                    is_recurring: bool = False, recurrence_type: str = None) -> int:
        """Добавляет новое напоминание"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            now = datetime.datetime.now()
            next_trigger = trigger_datetime if is_recurring else None
            
            cursor.execute('''
                INSERT INTO reminders (title, description, trigger_datetime, status,
                                     created_at, is_recurring, recurrence_type, next_trigger)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, description, trigger_datetime.isoformat(), 'Ожидает',
                  now.isoformat(), is_recurring, recurrence_type, 
                  next_trigger.isoformat() if next_trigger else None))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_all_reminders(self) -> List[Dict]:
        """Получает все напоминания"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, title, description, trigger_datetime, status, created_at,
                       is_recurring, recurrence_type, next_trigger
                FROM reminders
                ORDER BY trigger_datetime DESC
            ''')
            
            reminders = []
            for row in cursor.fetchall():
                reminders.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'trigger_datetime': row[3],
                    'status': row[4],
                    'created_at': row[5],
                    'is_recurring': bool(row[6]),
                    'recurrence_type': row[7],
                    'next_trigger': row[8]
                })
            
            return reminders
    
    def get_reminders_by_status(self, status: str) -> List[Dict]:
        """Получает напоминания по статусу"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, title, description, trigger_datetime, status, created_at,
                       is_recurring, recurrence_type, next_trigger
                FROM reminders
                WHERE status = ?
                ORDER BY trigger_datetime DESC
            ''', (status,))
            
            reminders = []
            for row in cursor.fetchall():
                reminders.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'trigger_datetime': row[3],
                    'status': row[4],
                    'created_at': row[5],
                    'is_recurring': bool(row[6]),
                    'recurrence_type': row[7],
                    'next_trigger': row[8]
                })
            
            return reminders
    
    def update_reminder_status(self, reminder_id: int, status: str):
        """Обновляет статус напоминания"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE reminders
                SET status = ?
                WHERE id = ?
            ''', (status, reminder_id))
            
            conn.commit()
    
    def delete_reminder(self, reminder_id: int):
        """Удаляет напоминание"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM reminders
                WHERE id = ?
            ''', (reminder_id,))
            
            conn.commit()
    
    def update_overdue_reminders(self):
        """Обновляет статус просроченных напоминаний"""
        now = datetime.datetime.now()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Получаем все напоминания со статусом "Ожидает" (кроме повторяющихся)
            cursor.execute('''
                SELECT id, trigger_datetime FROM reminders
                WHERE status = 'Ожидает' AND is_recurring = 0
            ''')
            
            for row in cursor.fetchall():
                reminder_id, trigger_str = row
                trigger_datetime = datetime.datetime.fromisoformat(trigger_str)
                
                # Если прошло больше 10 минут с момента срабатывания
                if now > trigger_datetime + datetime.timedelta(minutes=10):
                    cursor.execute('''
                        UPDATE reminders
                        SET status = 'Просрочено'
                        WHERE id = ?
                    ''', (reminder_id,))
            
            conn.commit()
    
    def get_due_reminders(self) -> List[Dict]:
        """Получает напоминания, которые должны сработать сейчас"""
        now = datetime.datetime.now()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Получаем напоминания, которые должны сработать (время уже наступило)
            # Добавляем небольшой буфер в 5 секунд, чтобы не пропустить уведомления
            five_seconds_ago = (now - datetime.timedelta(seconds=5)).isoformat()
            
            cursor.execute('''
                SELECT id, title, description, trigger_datetime, status, created_at,
                       is_recurring, recurrence_type, next_trigger
                FROM reminders
                WHERE status IN ('Ожидает', 'Отложено')
                AND trigger_datetime <= ?
            ''', (five_seconds_ago,))
            
            reminders = []
            for row in cursor.fetchall():
                reminders.append({
                    'id': row[0],
                    'title': row[1],
                    'description': row[2],
                    'trigger_datetime': row[3],
                    'status': row[4],
                    'created_at': row[5],
                    'is_recurring': bool(row[6]),
                    'recurrence_type': row[7],
                    'next_trigger': row[8]
                })
            
            return reminders
    
    def handle_recurring_reminder(self, reminder_id: int):
        """Обрабатывает повторяющиеся напоминания - создает новое напоминание для следующего периода"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Получаем данные текущего напоминания
            cursor.execute('''
                SELECT title, description, is_recurring, recurrence_type, trigger_datetime
                FROM reminders WHERE id = ?
            ''', (reminder_id,))
            
            row = cursor.fetchone()
            if row and row[2]:  # is_recurring
                title, description, is_recurring, recurrence_type, trigger_str = row
                trigger_datetime = datetime.datetime.fromisoformat(trigger_str)
                now = datetime.datetime.now()
                
                # Вычисляем следующее время срабатывания
                if recurrence_type == 'Каждый час':
                    next_trigger = now + datetime.timedelta(hours=1)
                elif recurrence_type == 'Каждый день':
                    next_trigger = now + datetime.timedelta(days=1)
                elif recurrence_type == 'Каждую неделю':
                    next_trigger = now + datetime.timedelta(weeks=1)
                else:
                    next_trigger = trigger_datetime + datetime.timedelta(days=1)
                
                # Создаем новое напоминание для следующего периода
                cursor.execute('''
                    INSERT INTO reminders (title, description, trigger_datetime, status,
                                         created_at, is_recurring, recurrence_type, next_trigger)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (title, description, next_trigger.isoformat(), 'Ожидает',
                      now.isoformat(), True, recurrence_type, next_trigger.isoformat()))
                
                # Отмечаем текущее напоминание как выполненное
                cursor.execute('''
                    UPDATE reminders
                    SET status = 'Готово'
                    WHERE id = ?
                ''', (reminder_id,))
            
            conn.commit()