import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import sqlite3
from database import ReminderDatabase
from notifications import NotificationManager
import threading

class ReminderApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Напоминалка для Windows 11")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Устанавливаем светло-оранжевый фон для всего приложения
        self.root.configure(bg='#fff5e6')
        
        # Инициализация базы данных и менеджера уведомлений
        self.db = ReminderDatabase()
        self.notification_manager = NotificationManager(self.db)
        
        # Запуск мониторинга уведомлений
        self.notification_manager.start_monitoring()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка напоминаний
        self.refresh_reminders_list()
        
        # Автоматическое обновление списка каждые 30 секунд
        self.auto_refresh()
        
        # Обработка закрытия приложения
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Создает элементы интерфейса"""
        # Главный контейнер с оранжевым фоном
        main_frame = tk.Frame(self.root, bg='#fff5e6', padx=10, pady=10)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="Напоминалка", font=('Arial', 16, 'bold'), 
                              bg='#fff5e6', fg='#d2691e')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Секция добавления напоминания
        self.create_add_reminder_section(main_frame)
        
        # Секция списка напоминаний
        self.create_reminders_list_section(main_frame)
    
    def create_add_reminder_section(self, parent):
        """Создает секцию для добавления напоминания"""
        # Фрейм для добавления напоминания с оранжевым фоном
        add_frame = tk.LabelFrame(parent, text="Добавить новое напоминание", 
                                 font=('Arial', 10, 'bold'), bg='#fff5e6', fg='#d2691e',
                                 padx=10, pady=10)
        add_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        add_frame.columnconfigure(1, weight=1)
        
        # Заголовок
        tk.Label(add_frame, text="Заголовок:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        self.title_entry = ttk.Entry(add_frame, width=40)
        self.title_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Описание
        tk.Label(add_frame, text="Описание:", bg='#fff5e6', fg='#8b4513').grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        self.description_entry = ttk.Entry(add_frame, width=40)
        self.description_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Настраиваем контекстные меню для полей ввода
        self.setup_entry_context_menus()
        
        # Дата и время
        datetime_frame = tk.Frame(add_frame, bg='#fff5e6')
        datetime_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        tk.Label(datetime_frame, text="Дата и время:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W)
        
        # Дата - отдельные поля
        date_frame = tk.Frame(datetime_frame, bg='#fff5e6')
        date_frame.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        now = datetime.datetime.now()
        
        # Год
        tk.Label(date_frame, text="Год:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W, padx=(0, 2))
        self.year_var = tk.StringVar(value=str(now.year))
        self.year_entry = ttk.Entry(date_frame, textvariable=self.year_var, width=6)
        self.year_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 5))
        
        # Месяц
        tk.Label(date_frame, text="Месяц:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=2, sticky=tk.W, padx=(0, 2))
        self.month_var = tk.StringVar(value=str(now.month).zfill(2))
        self.month_entry = ttk.Entry(date_frame, textvariable=self.month_var, width=4)
        self.month_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 5))
        
        # День
        tk.Label(date_frame, text="День:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=4, sticky=tk.W, padx=(0, 2))
        self.day_var = tk.StringVar(value=str(now.day).zfill(2))
        self.day_entry = ttk.Entry(date_frame, textvariable=self.day_var, width=4)
        self.day_entry.grid(row=0, column=5, sticky=tk.W, padx=(0, 10))
        
        # Время - отдельные поля
        time_frame = tk.Frame(datetime_frame, bg='#fff5e6')
        time_frame.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(5, 0))
        
        # Часы
        tk.Label(time_frame, text="Часы:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W, padx=(0, 2))
        self.hour_var = tk.StringVar(value=str(now.hour).zfill(2))
        self.hour_entry = ttk.Entry(time_frame, textvariable=self.hour_var, width=4)
        self.hour_entry.grid(row=0, column=1, sticky=tk.W, padx=(0, 5))
        
        # Минуты
        tk.Label(time_frame, text="Минуты:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=2, sticky=tk.W, padx=(0, 2))
        self.minute_var = tk.StringVar(value=str(now.minute).zfill(2))
        self.minute_entry = ttk.Entry(time_frame, textvariable=self.minute_var, width=4)
        self.minute_entry.grid(row=0, column=3, sticky=tk.W)
        
        # Быстрые кнопки времени
        quick_buttons_frame = tk.Frame(add_frame, bg='#fff5e6')
        quick_buttons_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        tk.Label(quick_buttons_frame, text="Быстрое время:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W)
        
        quick_buttons = tk.Frame(quick_buttons_frame, bg='#fff5e6')
        quick_buttons.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Кнопки с приглушенными цветами
        tk.Button(quick_buttons, text="Через 1 мин", command=lambda: self.set_quick_time(1), 
                 bg='#f5f5dc', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=(0, 5))
        tk.Button(quick_buttons, text="Через 5 мин", command=lambda: self.set_quick_time(5), 
                 bg='#ffcc80', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=1, padx=(0, 5))
        tk.Button(quick_buttons, text="Через 15 мин", command=lambda: self.set_quick_time(15), 
                 bg='#ffab91', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=(0, 5))
        tk.Button(quick_buttons, text="Через час", command=lambda: self.set_quick_time(60), 
                 bg='#ce93d8', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=3, padx=(0, 5))
        tk.Button(quick_buttons, text="Через сутки", command=lambda: self.set_quick_time(1440), 
                 bg='#b39ddb', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=4)
        
        # Повторяющиеся напоминания
        repeat_frame = tk.Frame(add_frame, bg='#fff5e6')
        repeat_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.is_recurring_var = tk.BooleanVar()
        self.recurring_check = tk.Checkbutton(repeat_frame, text="Повторяющееся напоминание", 
                                             variable=self.is_recurring_var, 
                                             command=self.toggle_recurrence_options,
                                             bg='#fff5e6', fg='#8b4513', selectcolor='#ff9800')
        self.recurring_check.grid(row=0, column=0, sticky=tk.W)
        
        self.recurrence_var = tk.StringVar(value="Каждый день")
        self.recurrence_combo = ttk.Combobox(repeat_frame, textvariable=self.recurrence_var, 
                                           values=["Каждый час", "Каждый день", "Каждую неделю"],
                                           state="disabled", width=15)
        self.recurrence_combo.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Кнопка добавления
        tk.Button(add_frame, text="Добавить напоминание", command=self.add_reminder,
                 bg='#81c784', fg='#2c2c2c', font=('Arial', 10, 'bold'), 
                 padx=20, pady=5).grid(row=5, column=0, columnspan=2, pady=(10, 0))
    
    def create_reminders_list_section(self, parent):
        """Создает секцию списка напоминаний"""
        # Фрейм для списка напоминаний
        list_frame = tk.LabelFrame(parent, text="Список напоминаний", 
                                  font=('Arial', 10, 'bold'), bg='#fff5e6', fg='#d2691e',
                                  padx=10, pady=10)
        list_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(1, weight=1)
        
        # Фильтр по статусу
        filter_frame = tk.Frame(list_frame, bg='#fff5e6')
        filter_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        tk.Label(filter_frame, text="Фильтр по статусу:", bg='#fff5e6', fg='#8b4513').grid(row=0, column=0, sticky=tk.W)
        
        self.status_filter_var = tk.StringVar(value="Все")
        self.status_filter = ttk.Combobox(filter_frame, textvariable=self.status_filter_var,
                                        values=["Все", "Ожидает", "Готово", "Просрочено", "Отменено", "Отложено"],
                                        state="readonly", width=15)
        self.status_filter.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        self.status_filter.bind('<<ComboboxSelected>>', self.on_filter_change)
        
        # Кнопка обновления
        tk.Button(filter_frame, text="Обновить", command=self.refresh_reminders_list,
                 bg='#90caf9', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=2, sticky=tk.W, padx=(10, 0))
        
        # Кнопка тестирования уведомлений
        tk.Button(filter_frame, text="Тест уведомлений", command=self.test_notifications,
                 bg='#ffcc80', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=3, sticky=tk.W, padx=(10, 0))
        
        # Настройки уведомлений
        notification_frame = tk.Frame(filter_frame, bg='#fff5e6')
        notification_frame.grid(row=0, column=4, sticky=tk.W, padx=(20, 0))
        
        self.show_popup_var = tk.BooleanVar(value=True)
        self.show_system_var = tk.BooleanVar(value=True)
        
        tk.Checkbutton(notification_frame, text="Popup уведомления", variable=self.show_popup_var,
                      command=self.update_notification_settings, bg='#fff5e6', fg='#8b4513',
                      selectcolor='#ff9800').pack(side='left', padx=(0, 10))
        
        tk.Checkbutton(notification_frame, text="Системные уведомления", variable=self.show_system_var,
                      command=self.update_notification_settings, bg='#fff5e6', fg='#8b4513',
                      selectcolor='#ff9800').pack(side='left')
        
        # Таблица напоминаний
        columns = ("ID", "Заголовок", "Описание", "Время срабатывания", "Статус", "Создано")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Заголовок", text="Заголовок")
        self.tree.heading("Описание", text="Описание")
        self.tree.heading("Время срабатывания", text="Время срабатывания")
        self.tree.heading("Статус", text="Статус")
        self.tree.heading("Создано", text="Создано")
        
        self.tree.column("ID", width=50, minwidth=50)
        self.tree.column("Заголовок", width=150)
        self.tree.column("Описание", width=200)
        self.tree.column("Время срабатывания", width=150)
        self.tree.column("Статус", width=100)
        self.tree.column("Создано", width=150)
        
        # Настройка стиля шапки таблицы
        style = ttk.Style()
        style.configure("Treeview.Heading", background='#e3f2fd', foreground='#01579b', font=('Arial', 10, 'bold'))
        
        # Скроллбар для таблицы
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Контекстное меню
        self.create_context_menu()
        
        # Кнопки управления
        buttons_frame = tk.Frame(list_frame, bg='#fff5e6')
        buttons_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        tk.Button(buttons_frame, text="Отметить как готово", command=self.mark_as_done,
                 bg='#81c784', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=0, padx=(0, 5))
        tk.Button(buttons_frame, text="Отменить", command=self.mark_as_cancelled,
                 bg='#ef9a9a', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=1, padx=(0, 5))
        tk.Button(buttons_frame, text="Удалить", command=self.delete_reminder,
                 bg='#bdbdbd', fg='#2c2c2c', font=('Arial', 9, 'bold')).grid(row=0, column=2, padx=(0, 5))
    
    def setup_entry_context_menus(self):
        """Настраивает контекстные меню для полей ввода заголовка и описания"""
        # Контекстное меню для поля заголовка
        self.title_context_menu = tk.Menu(self.root, tearoff=0)
        self.title_context_menu.add_command(label="Копировать", command=lambda: self.copy_to_clipboard(self.title_entry.get()))
        self.title_context_menu.add_command(label="Вставить", command=lambda: self.paste_from_clipboard(self.title_entry))
        self.title_entry.bind("<Button-3>", lambda e: self.show_entry_context_menu(e, self.title_context_menu))
        
        # Контекстное меню для поля описания
        self.description_context_menu = tk.Menu(self.root, tearoff=0)
        self.description_context_menu.add_command(label="Копировать", command=lambda: self.copy_to_clipboard(self.description_entry.get()))
        self.description_context_menu.add_command(label="Вставить", command=lambda: self.paste_from_clipboard(self.description_entry))
        self.description_entry.bind("<Button-3>", lambda e: self.show_entry_context_menu(e, self.description_context_menu))
        
        # Добавляем горячие клавиши для копирования/вставки
        self.title_entry.bind("<Control-c>", lambda e: self.copy_to_clipboard(self.title_entry.get()))
        self.title_entry.bind("<Control-v>", lambda e: self.paste_from_clipboard(self.title_entry))
        self.description_entry.bind("<Control-c>", lambda e: self.copy_to_clipboard(self.description_entry.get()))
        self.description_entry.bind("<Control-v>", lambda e: self.paste_from_clipboard(self.description_entry))

    def copy_to_clipboard(self, text):
        """Копирует текст в буфер обмена"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()  # Обновляем буфер обмена
        return "break"

    def paste_from_clipboard(self, entry_widget):
        """Вставляет текст из буфера обмена в поле ввода"""
        try:
            clipboard_text = self.root.clipboard_get()
            if clipboard_text:
                entry_widget.delete(0, tk.END)
                entry_widget.insert(0, clipboard_text)
        except tk.TclError:
            pass  # Буфер обмена пуст или содержит не текст
        return "break"

    def show_entry_context_menu(self, event, menu):
        """Показывает контекстное меню для поля ввода"""
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def create_context_menu(self):
        """Создает контекстное меню для таблицы"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Редактировать", command=self.edit_reminder)
        self.context_menu.add_command(label="Копировать текст", command=self.copy_selected_reminder_text_menu)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Отметить как готово", command=self.mark_as_done)
        self.context_menu.add_command(label="Отменить", command=self.mark_as_cancelled)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Удалить", command=self.delete_reminder)
        
        self.tree.bind("<Button-3>", self.show_context_menu)  # Правая кнопка мыши
        
        # Добавляем возможность копирования текста из таблицы
        self.tree.bind("<Control-c>", self.copy_selected_reminder_text)
        
        # Добавляем обработчик двойного клика для редактирования
        self.tree.bind("<Double-1>", self.edit_reminder)
    
    def copy_selected_reminder_text_menu(self):
        """Копирует текст заголовка и описания выбранного напоминания (для контекстного меню)"""
        selected_items = self.tree.selection()
        if selected_items:
            item = selected_items[0]
            values = self.tree.item(item, 'values')
            if len(values) >= 3:  # ID, Заголовок, Описание
                title = values[1] if values[1] else ""
                description = values[2] if values[2] else ""
                text_to_copy = f"Заголовок: {title}\nОписание: {description}"
                self.copy_to_clipboard(text_to_copy)
                # Также копируем заголовок в поле заголовка
                self.title_entry.delete(0, tk.END)
                self.title_entry.insert(0, title)
                # И описание в поле описания
                self.description_entry.delete(0, tk.END)
                self.description_entry.insert(0, description)

    def copy_selected_reminder_text(self, event):
        """Копирует текст заголовка и описания выбранного напоминания в буфер обмена"""
        self.copy_selected_reminder_text_menu()

    def edit_reminder(self, event=None):
        """Открывает окно редактирования напоминания"""
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("Предупреждение", "Выберите напоминание для редактирования!")
            return
        
        item = selected_items[0]
        values = self.tree.item(item, 'values')
        if len(values) < 6:
            messagebox.showerror("Ошибка", "Не удалось получить данные напоминания!")
            return
        
        reminder_id = int(values[0])
        title = values[1] if values[1] else ""
        description = values[2] if values[2] else ""
        trigger_datetime_str = values[3] if values[3] else ""
        status = values[4] if values[4] else ""
        
        # Открываем окно редактирования
        self.open_edit_window(reminder_id, title, description, trigger_datetime_str, status)

    def open_edit_window(self, reminder_id, title, description, trigger_datetime_str, status):
        """Открывает окно редактирования напоминания"""
        # Создаем новое окно
        edit_window = tk.Toplevel(self.root)
        edit_window.title(f"Редактирование напоминания #{reminder_id}")
        edit_window.geometry("500x400")
        edit_window.configure(bg='#fff5e6')
        edit_window.resizable(True, True)
        
        # Делаем окно модальным
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        # Центрируем окно
        edit_window.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        # Главный фрейм
        main_frame = tk.Frame(edit_window, bg='#fff5e6', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Заголовок окна
        title_label = tk.Label(main_frame, text=f"Редактирование напоминания #{reminder_id}", 
                              font=('Arial', 14, 'bold'), bg='#fff5e6', fg='#d2691e')
        title_label.pack(pady=(0, 20))
        
        # Поле заголовка
        tk.Label(main_frame, text="Заголовок:", bg='#fff5e6', fg='#8b4513', 
                font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        title_entry = tk.Entry(main_frame, width=50, font=('Arial', 10))
        title_entry.pack(fill=tk.X, pady=(5, 10))
        title_entry.insert(0, title)
        
        # Поле описания
        tk.Label(main_frame, text="Описание:", bg='#fff5e6', fg='#8b4513', 
                font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        description_text = tk.Text(main_frame, height=6, width=50, font=('Arial', 10))
        description_text.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        description_text.insert('1.0', description)
        
        # Фрейм для даты и времени
        datetime_frame = tk.Frame(main_frame, bg='#fff5e6')
        datetime_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(datetime_frame, text="Дата и время срабатывания:", bg='#fff5e6', fg='#8b4513', 
                font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        
        # Парсим дату и время
        try:
            # Пробуем сначала ISO формат
            trigger_datetime = datetime.datetime.fromisoformat(trigger_datetime_str)
            print(f"Время напоминания (ISO): {trigger_datetime}")
        except:
            try:
                # Пробуем формат "DD.MM.YYYY HH:MM"
                trigger_datetime = datetime.datetime.strptime(trigger_datetime_str, "%d.%m.%Y %H:%M")
                print(f"Время напоминания (DD.MM.YYYY): {trigger_datetime}")
            except Exception as e:
                print(f"Ошибка парсинга времени: {e}, строка: {trigger_datetime_str}")
                trigger_datetime = datetime.datetime.now()
        
        # Поля для даты и времени
        date_time_entry = tk.Entry(datetime_frame, width=30, font=('Arial', 10))
        date_time_entry.pack(fill=tk.X, pady=(5, 10))
        date_time_entry.insert(0, trigger_datetime.strftime("%Y-%m-%d %H:%M"))
        
        # Кнопки
        buttons_frame = tk.Frame(main_frame, bg='#fff5e6')
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        def save_changes():
            """Сохраняет изменения"""
            try:
                new_title = title_entry.get().strip()
                new_description = description_text.get('1.0', tk.END).strip()
                new_datetime_str = date_time_entry.get().strip()
                
                if not new_title:
                    messagebox.showerror("Ошибка", "Заголовок не может быть пустым!")
                    return
                
                # Парсим новую дату и время
                try:
                    new_datetime = datetime.datetime.strptime(new_datetime_str, "%Y-%m-%d %H:%M")
                except ValueError:
                    messagebox.showerror("Ошибка", "Неверный формат даты и времени!\nИспользуйте: ГГГГ-ММ-ДД ЧЧ:ММ")
                    return
                
                # Обновляем напоминание в базе данных
                with sqlite3.connect(self.db.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE reminders
                        SET title = ?, description = ?, trigger_datetime = ?
                        WHERE id = ?
                    ''', (new_title, new_description, new_datetime.isoformat(), reminder_id))
                    conn.commit()
                
                # Обновляем список напоминаний
                self.refresh_reminders_list()
                
                messagebox.showinfo("Успех", "Напоминание успешно обновлено!")
                edit_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")
        
        def cancel_edit():
            """Отменяет редактирование"""
            edit_window.destroy()
        
        # Кнопки управления
        tk.Button(buttons_frame, text="Сохранить", command=save_changes,
                 bg='#81c784', fg='#2c2c2c', font=('Arial', 10, 'bold'),
                 padx=20, pady=5).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(buttons_frame, text="Отменить", command=cancel_edit,
                 bg='#ef9a9a', fg='#2c2c2c', font=('Arial', 10, 'bold'),
                 padx=20, pady=5).pack(side=tk.LEFT)

    def show_context_menu(self, event):
        """Показывает контекстное меню"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            self.context_menu.post(event.x_root, event.y_root)
    
    def set_quick_time(self, minutes):
        """Устанавливает время срабатывания через указанное количество минут"""
        now = datetime.datetime.now()
        trigger_time = now + datetime.timedelta(minutes=minutes)
        
        self.year_var.set(str(trigger_time.year))
        self.month_var.set(str(trigger_time.month).zfill(2))
        self.day_var.set(str(trigger_time.day).zfill(2))
        self.hour_var.set(str(trigger_time.hour).zfill(2))
        self.minute_var.set(str(trigger_time.minute).zfill(2))
    
    def toggle_recurrence_options(self):
        """Включает/выключает опции повторения"""
        if self.is_recurring_var.get():
            self.recurrence_combo.config(state="readonly")
        else:
            self.recurrence_combo.config(state="disabled")
    
    def add_reminder(self):
        """Добавляет новое напоминание"""
        title = self.title_entry.get().strip()
        description = self.description_entry.get().strip()
        
        if not title:
            messagebox.showerror("Ошибка", "Введите заголовок напоминания!")
            return
        
        try:
            # Парсим дату и время из отдельных полей с валидацией
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = int(self.day_var.get())
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
            
            # Валидация значений
            if year < 2024 or year > 2030:
                messagebox.showerror("Ошибка", "Год должен быть между 2024 и 2030!")
                return
            
            if month < 1 or month > 12:
                messagebox.showerror("Ошибка", "Месяц должен быть от 1 до 12!")
                return
            
            if day < 1 or day > 31:
                messagebox.showerror("Ошибка", "День должен быть от 1 до 31!")
                return
            
            if hour < 0 or hour > 23:
                messagebox.showerror("Ошибка", "Часы должны быть от 0 до 23!")
                return
            
            if minute < 0 or minute > 59:
                messagebox.showerror("Ошибка", "Минуты должны быть от 0 до 59!")
                return
            
            trigger_datetime = datetime.datetime(year, month, day, hour, minute)
            
            # Проверяем, что время в будущем
            if trigger_datetime <= datetime.datetime.now():
                messagebox.showerror("Ошибка", "Время срабатывания должно быть в будущем!")
                return
            
            # Добавляем напоминание в базу данных
            is_recurring = self.is_recurring_var.get()
            recurrence_type = self.recurrence_var.get() if is_recurring else None
            
            self.db.add_reminder(title, description, trigger_datetime, is_recurring, recurrence_type)
            
            # Очищаем поля
            self.title_entry.delete(0, tk.END)
            self.description_entry.delete(0, tk.END)
            
            # Устанавливаем текущее время
            now = datetime.datetime.now()
            self.year_var.set(str(now.year))
            self.month_var.set(str(now.month).zfill(2))
            self.day_var.set(str(now.day).zfill(2))
            self.hour_var.set(str(now.hour).zfill(2))
            self.minute_var.set(str(now.minute).zfill(2))
            
            self.is_recurring_var.set(False)
            self.toggle_recurrence_options()
            
            # Обновляем список
            self.refresh_reminders_list()
            
            messagebox.showinfo("Успех", "Напоминание добавлено!")
            
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Неверный формат даты или времени!\n{str(e)}")
    
    def refresh_reminders_list(self):
        """Обновляет список напоминаний"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Получаем напоминания
        status_filter = self.status_filter_var.get()
        if status_filter == "Все":
            reminders = self.db.get_all_reminders()
        else:
            reminders = self.db.get_reminders_by_status(status_filter)
        
        # Заполняем таблицу
        for reminder in reminders:
            trigger_time = datetime.datetime.fromisoformat(reminder['trigger_datetime'])
            created_time = datetime.datetime.fromisoformat(reminder['created_at'])
            
            # Определяем цвет строки в зависимости от статуса
            tags = []
            if reminder['status'] == 'Просрочено':
                tags.append('overdue')
            elif reminder['status'] == 'Готово':
                tags.append('done')
            elif reminder['status'] == 'Отменено':
                tags.append('cancelled')
            elif reminder['status'] == 'Отложено':
                tags.append('snoozed')
            elif reminder['status'] == 'Ожидает':
                tags.append('pending')
            
            item = self.tree.insert("", "end", values=(
                reminder['id'],
                reminder['title'],
                reminder['description'] or "",
                trigger_time.strftime("%d.%m.%Y %H:%M"),
                reminder['status'],
                created_time.strftime("%d.%m.%Y %H:%M")
            ), tags=tags)
        
        # Настройка цветов
        self.tree.tag_configure('overdue', background='#e1bee7')  # Сиреневый
        self.tree.tag_configure('done', background='#e8f5e8')
        self.tree.tag_configure('cancelled', background='#fce4ec')  # Розовый
        self.tree.tag_configure('snoozed', background='#fff3e0')
        self.tree.tag_configure('pending', background='#fff9c4')  # Светло-желтый
    
    def on_filter_change(self, event=None):
        """Обработчик изменения фильтра"""
        self.refresh_reminders_list()
    
    def get_selected_reminder_id(self):
        """Получает ID выбранного напоминания"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите напоминание!")
            return None
        
        item = selection[0]
        # Получаем ID из первой колонки (ID)
        return self.tree.item(item, 'values')[0]
    
    def mark_as_done(self):
        """Отмечает напоминание как готовое"""
        reminder_id = self.get_selected_reminder_id()
        if reminder_id:
            self.db.update_reminder_status(int(reminder_id), 'Готово')
            # Удаляем из показанных уведомлений
            self.notification_manager.shown_reminders.discard(int(reminder_id))
            self.refresh_reminders_list()
    
    def mark_as_cancelled(self):
        """Отмечает напоминание как отмененное"""
        reminder_id = self.get_selected_reminder_id()
        if reminder_id:
            self.db.update_reminder_status(int(reminder_id), 'Отменено')
            # Удаляем из показанных уведомлений
            self.notification_manager.shown_reminders.discard(int(reminder_id))
            self.refresh_reminders_list()
    
    def delete_reminder(self):
        """Удаляет напоминание"""
        reminder_id = self.get_selected_reminder_id()
        if reminder_id:
            if messagebox.askyesno("Подтверждение", "Удалить выбранное напоминание?"):
                self.db.delete_reminder(int(reminder_id))
                # Удаляем из показанных уведомлений
                self.notification_manager.shown_reminders.discard(int(reminder_id))
                self.refresh_reminders_list()
    
    def update_notification_settings(self):
        """Обновляет настройки уведомлений"""
        self.notification_manager.show_popup_notifications = self.show_popup_var.get()
        self.notification_manager.show_system_notifications = self.show_system_var.get()
        print(f"Настройки уведомлений обновлены: Popup={self.show_popup_var.get()}, Системные={self.show_system_var.get()}")

    def auto_refresh(self):
        """Автоматически обновляет список каждые 15 секунд"""
        self.refresh_reminders_list()
        self.root.after(15000, self.auto_refresh)  # 15 секунд
    

    def test_notifications(self):
        """Тестирует уведомления"""
        test_reminder = {
            'id': 999,
            'title': 'Тестовое напоминание',
            'description': 'Это тестовое уведомление для проверки работы системы',
            'trigger_datetime': datetime.datetime.now().isoformat(),
            'status': 'Ожидает'
        }
        
        # Запускаем уведомление в отдельном потоке
        import threading
        threading.Thread(target=self.notification_manager._show_notification, args=(test_reminder,), daemon=True).start()
        
        messagebox.showinfo("Тест", "Тестовое уведомление отправлено!\nДолжны появиться:\n- Системное уведомление в углу экрана\n- Popup окно поверх всех окон")
    
    def on_closing(self):
        """Обработчик закрытия приложения"""
        self.notification_manager.stop_monitoring()
        self.root.destroy()
    
    def run(self):
        """Запускает приложение"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ReminderApp()
    app.run()