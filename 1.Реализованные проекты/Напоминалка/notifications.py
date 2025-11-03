import tkinter as tk
from tkinter import messagebox
import threading
import time
import datetime
from database import ReminderDatabase
import sys

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False
    print("Plyer не установлен. Установите: pip install plyer")

class NotificationManager:
    def __init__(self, db: ReminderDatabase):
        self.db = db
        self.running = False
        self.check_thread = None
        self.notification_window = None
        self.shown_reminders = set()  # Множество ID напоминаний, для которых уже показаны уведомления
        self.show_popup_notifications = True  # Показывать popup уведомления
        self.show_system_notifications = True  # Показывать системные уведомления
    
    def start_monitoring(self):
        """Запускает мониторинг напоминаний в отдельном потоке"""
        if not self.running:
            self.running = True
            self.check_thread = threading.Thread(target=self._monitor_reminders, daemon=True)
            self.check_thread.start()
    
    def stop_monitoring(self):
        """Останавливает мониторинг напоминаний"""
        self.running = False
        if self.check_thread:
            self.check_thread.join(timeout=1)
    
    def clear_shown_reminders(self):
        """Очищает список показанных уведомлений"""
        self.shown_reminders.clear()
    
    def _monitor_reminders(self):
        """Мониторит напоминания и показывает уведомления"""
        while self.running:
            try:
                # Обновляем статусы просроченных напоминаний
                self.db.update_overdue_reminders()
                
                # Получаем напоминания, которые должны сработать
                due_reminders = self.db.get_due_reminders()
                
                for reminder in due_reminders:
                    if reminder['status'] in ['Ожидает', 'Отложено'] and reminder['id'] not in self.shown_reminders:
                        # Проверяем, что прошло достаточно времени с момента создания напоминания
                        # (минимум 30 секунд, чтобы избежать уведомлений сразу после создания)
                        created_time = datetime.datetime.fromisoformat(reminder['created_at'])
                        time_since_creation = datetime.datetime.now() - created_time
                        
                        if time_since_creation.total_seconds() >= 30:  # 30 секунд
                            # Если напоминание было отложено, переводим его в статус "Ожидает"
                            if reminder['status'] == 'Отложено':
                                self.db.update_reminder_status(reminder['id'], 'Ожидает')
                            
                            # Показываем уведомление только один раз
                            self._show_notification(reminder)
                            self.shown_reminders.add(reminder['id'])
                            
                            # Если это повторяющееся напоминание, создаем новое для следующего периода
                            if reminder['is_recurring']:
                                self.db.handle_recurring_reminder(reminder['id'])
                            else:
                                # Отмечаем как просроченное (будет обновлено через 5 минут)
                                pass
                
                # Проверяем каждые 10 секунд для более быстрого отклика
                time.sleep(10)
                
            except Exception as e:
                print(f"Ошибка в мониторинге напоминаний: {e}")
                time.sleep(30)  # При ошибке ждем дольше
    
    def _show_notification(self, reminder):
        """Показывает уведомление о напоминании"""
        title = reminder['title']
        
        # Показываем системные уведомления, если включены
        if self.show_system_notifications and PLYER_AVAILABLE:
            try:
                notification.notify(
                    title=title,
                    message="Время напоминания!",
                    timeout=10,
                    app_name="Напоминалка"
                )
                print(f"Системное уведомление отправлено: {title}")
            except Exception as e:
                print(f"Ошибка системного уведомления: {e}")
        
        # Показываем popup окно, если включено
        if self.show_popup_notifications:
            self._show_popup_notification(reminder)
    
    def _show_popup_notification(self, reminder):
        """Показывает popup окно с напоминанием"""
        if self.notification_window and self.notification_window.winfo_exists():
            return  # Уже есть открытое окно
        
        # Создаем новое окно уведомления
        self.notification_window = tk.Toplevel()
        self.notification_window.title("Напоминание")
        self.notification_window.geometry("400x200")
        self.notification_window.attributes('-topmost', True)  # Поверх всех окон
        self.notification_window.resizable(False, False)
        
        # Центрируем окно
        self.notification_window.update_idletasks()
        x = (self.notification_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.notification_window.winfo_screenheight() // 2) - (200 // 2)
        self.notification_window.geometry(f"400x200+{x}+{y}")
        
        # Создаем содержимое окна
        frame = tk.Frame(self.notification_window, bg='#f0f0f0', padx=20, pady=20)
        frame.pack(fill='both', expand=True)
        
        # Заголовок
        title_label = tk.Label(
            frame, 
            text=reminder['title'], 
            font=('Arial', 14, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 10))
        
        # Описание убрано - показываем только заголовок
        
        # Время срабатывания
        trigger_time = datetime.datetime.fromisoformat(reminder['trigger_datetime'])
        time_label = tk.Label(
            frame, 
            text=f"Время: {trigger_time.strftime('%d.%m.%Y %H:%M')}", 
            font=('Arial', 9),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        time_label.pack(pady=(0, 20))
        
        # Кнопки
        button_frame = tk.Frame(frame, bg='#f0f0f0')
        button_frame.pack(pady=(0, 10))
        
        def mark_done():
            self.db.update_reminder_status(reminder['id'], 'Готово')
            # Удаляем из показанных уведомлений
            self.shown_reminders.discard(reminder['id'])
            if self.notification_window:
                self.notification_window.destroy()
                self.notification_window = None
        
        def mark_cancelled():
            self.db.update_reminder_status(reminder['id'], 'Отменено')
            # Удаляем из показанных уведомлений
            self.shown_reminders.discard(reminder['id'])
            if self.notification_window:
                self.notification_window.destroy()
                self.notification_window = None
        
        def snooze():
            # Откладываем на 5 минут
            new_time = datetime.datetime.now() + datetime.timedelta(minutes=5)
            self.db.update_reminder_status(reminder['id'], 'Отложено')
            # Обновляем время срабатывания
            import sqlite3
            conn = sqlite3.connect(self.db.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE reminders 
                SET trigger_datetime = ? 
                WHERE id = ?
            ''', (new_time.isoformat(), reminder['id']))
            conn.commit()
            conn.close()
            
            # Удаляем из показанных уведомлений, чтобы при новом времени срабатывания показалось снова
            self.shown_reminders.discard(reminder['id'])
            if self.notification_window:
                self.notification_window.destroy()
                self.notification_window = None
        
        # Кнопка "Готово"
        done_btn = tk.Button(
            button_frame, 
            text="Готово", 
            command=mark_done,
            bg='#27ae60',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        done_btn.pack(side='left', padx=(0, 10))
        
        # Кнопка "Отложить"
        snooze_btn = tk.Button(
            button_frame, 
            text="Отложить (5 мин)", 
            command=snooze,
            bg='#f39c12',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        snooze_btn.pack(side='left', padx=(0, 10))
        
        # Кнопка "Отменить"
        cancel_btn = tk.Button(
            button_frame, 
            text="Отменить", 
            command=mark_cancelled,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 10, 'bold'),
            padx=20,
            pady=5
        )
        cancel_btn.pack(side='left')
        
        # Автоматически закрываем окно через 30 секунд
        def auto_close():
            if self.notification_window and self.notification_window.winfo_exists():
                self.notification_window.destroy()
                self.notification_window = None
        
        self.notification_window.after(30000, auto_close)  # 30 секунд
        
        # Принудительно обновляем окно для отображения кнопок
        self.notification_window.update()
        
        # Звуковой сигнал (если доступен)
        try:
            import winsound
            winsound.Beep(1000, 500)  # Частота 1000 Гц, длительность 500 мс
        except ImportError:
            pass  # winsound доступен только на Windows