#!/usr/bin/env python3
"""
CLI Password Manager
Приложение для хранения паролей с шифрованием
"""

import os
import sys
import hashlib
import sqlite3
import secrets
import string
from cryptography.fernet import Fernet
from getpass import getpass
import argparse


class PasswordManager:
    def __init__(self, db_path="passwords.db", key_path=".key"):
        self.db_path = db_path
        self.key_path = key_path
        self.key = None
        self.cipher_suite = None
        self.conn = None
        
    def initialize_database(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect(self.db_path)
        cursor = self.conn.cursor()
        
        # Создание таблицы для хранения хеша мастер-пароля
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS master_password (
                id INTEGER PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        ''')
        
        # Создание таблицы для хранения паролей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password TEXT NOT NULL,
                UNIQUE(name)
            )
        ''')
        
        self.conn.commit()
        
    def load_key(self):
        """Загрузка ключа шифрования"""
        with open(self.key_path, 'rb') as key_file:
            key = key_file.read()
        self.cipher_suite = Fernet(key)
        
    def get_or_create_key(self):
        """Получение или создание ключа шифрования"""
        if os.path.exists(self.key_path):
            self.load_key()
        else:
            # Если файл ключа отсутствует, это означает, что система была сброшена
            print("Файл ключа шифрования отсутствует!")
            print("Система была сброшена. Необходимо создать мастер-пароль заново.")
            print("Запустите программу с командой 'python password_manager.py' для настройки.")
            sys.exit(1)
        
    def hash_password(self, password):
        """Хеширование пароля с SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
        
    def setup_master_password(self):
        """Настройка мастер-пароля при первом запуске"""
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
            
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM master_password")
        count = cursor.fetchone()[0]
        
        # Если файл ключа отсутствует, но есть запись в БД - удаляем запись
        if count > 0 and not os.path.exists(self.key_path):
            print("Файл ключа отсутствует. Очистка базы данных...")
            cursor.execute("DELETE FROM master_password")
            cursor.execute("DELETE FROM passwords")
            self.conn.commit()
            count = 0
        
        # Проверяем, нужно ли создавать мастер-пароль
        if count == 0:
            print("Первый запуск программы. Создайте мастер-пароль:")
            master_password = getpass("Введите мастер-пароль: ")
            confirm_password = getpass("Подтвердите мастер-пароль: ")
            
            if master_password != confirm_password:
                print("Пароли не совпадают!")
                sys.exit(1)
                
            password_hash = self.hash_password(master_password)
            cursor.execute("INSERT INTO master_password (password_hash) VALUES (?)", (password_hash,))
            self.conn.commit()
            
            # Создаем ключ шифрования только после создания мастер-пароля
            key = Fernet.generate_key()
            with open(self.key_path, 'wb') as key_file:
                key_file.write(key)
            print(f"Создан ключ шифрования: {self.key_path}")
            print("Мастер-пароль создан успешно!")
            
    def verify_master_password(self):
        """Проверка мастер-пароля"""
        master_password = getpass("Введите мастер-пароль: ")
        password_hash = self.hash_password(master_password)
        
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT password_hash FROM master_password LIMIT 1")
        stored_hash = cursor.fetchone()
        
        if not stored_hash or stored_hash[0] != password_hash:
            print("Неверный мастер-пароль!")
            sys.exit(1)
            
        return True
        
    def encrypt_password(self, password):
        """Шифрование пароля"""
        return self.cipher_suite.encrypt(password.encode()).decode()
        
    def decrypt_password(self, encrypted_password):
        """Расшифровка пароля"""
        return self.cipher_suite.decrypt(encrypted_password.encode()).decode()
        
    def add_password(self, name, username, password):
        """Добавление нового пароля"""
        # Загружаем ключ шифрования
        if not self.key:
            self.get_or_create_key()
            self.key = "loaded"  # Устанавливаем флаг загрузки
        
        encrypted_password = self.encrypt_password(password)
        
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
        
        cursor = self.conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO passwords (name, login, password_encrypted) VALUES (?, ?, ?)",
                (name, username, encrypted_password)
            )
            self.conn.commit()
            print(f"Пароль для '{name}' успешно добавлен!")
        except sqlite3.IntegrityError:
            print(f"Запись с названием '{name}' уже существует!")
            
    def get_password(self, name):
        """Получение пароля по названию"""
        # Загружаем ключ шифрования
        if not self.key:
            self.get_or_create_key()
            self.key = "loaded"  # Устанавливаем флаг загрузки
            
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT login, password_encrypted FROM passwords WHERE name = ?", (name,))
        result = cursor.fetchone()
        
        if result:
            username, encrypted_password = result
            password = self.decrypt_password(encrypted_password)
            print(f"Название: {name}")
            print(f"Логин: {username}")
            print(f"Пароль: {password}")
        else:
            print(f"Запись с названием '{name}' не найдена!")
            
    def list_passwords(self):
        """Список всех сохраненных записей"""
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
        
        cursor = self.conn.cursor()
        cursor.execute("SELECT name, login FROM passwords ORDER BY name")
        results = cursor.fetchall()
        
        if results:
            print("\nСохраненные записи:")
            print("-" * 50)
            for name, username in results:
                print(f"Название: {name}")
                print(f"Логин: {username}")
                print("-" * 50)
        else:
            print("Нет сохраненных записей.")
            
    def delete_password(self, name):
        """Удаление записи по названию"""
        # Инициализируем соединение с базой данных
        if not self.conn:
            self.conn = sqlite3.connect(self.db_path)
        
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM passwords WHERE name = ?", (name,))
        
        if cursor.rowcount > 0:
            self.conn.commit()
            print(f"Запись '{name}' успешно удалена!")
        else:
            print(f"Запись с названием '{name}' не найдена!")
            
    def generate_password(self, length=16, include_symbols=True, exclude_similar=True, 
                         use_uppercase=True, use_lowercase=True, use_digits=True, use_special=True):
        """Генерация случайного пароля с настройкой типов символов"""
        characters = ""
        
        # Добавляем символы в зависимости от настроек
        if use_uppercase:
            characters += string.ascii_uppercase
        if use_lowercase:
            characters += string.ascii_lowercase
        if use_digits:
            characters += string.digits
        if use_special and include_symbols:
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        # Проверяем, что есть хотя бы один тип символов
        if not characters:
            raise ValueError("Необходимо выбрать хотя бы один тип символов!")
        
        # Исключаем похожие символы для повышения безопасности
        if exclude_similar:
            similar_chars = "0OoIl1|"  # 0, O, o, I, l, 1, |
            characters = ''.join(char for char in characters if char not in similar_chars)
            
        password = ''.join(secrets.choice(characters) for _ in range(length))
        return password
    
    def get_password_settings(self):
        """Интерактивный выбор настроек генерации пароля"""
        print("\nНастройка генерации пароля:")
        print("Выберите типы символов для пароля:")
        
        # Заглавные буквы
        while True:
            choice = input("1. Заглавные буквы (A-Z)? (д/н): ").lower().strip()
            if choice in ['д', 'да', 'y', 'yes', '1']:
                use_uppercase = True
                break
            elif choice in ['н', 'нет', 'n', 'no', '0']:
                use_uppercase = False
                break
            else:
                print("Пожалуйста, введите 'д' или 'н'")
        
        # Строчные буквы
        while True:
            choice = input("2. Строчные буквы (a-z)? (д/н): ").lower().strip()
            if choice in ['д', 'да', 'y', 'yes', '1']:
                use_lowercase = True
                break
            elif choice in ['н', 'нет', 'n', 'no', '0']:
                use_lowercase = False
                break
            else:
                print("Пожалуйста, введите 'д' или 'н'")
        
        # Цифры
        while True:
            choice = input("3. Цифры (0-9)? (д/н): ").lower().strip()
            if choice in ['д', 'да', 'y', 'yes', '1']:
                use_digits = True
                break
            elif choice in ['н', 'нет', 'n', 'no', '0']:
                use_digits = False
                break
            else:
                print("Пожалуйста, введите 'д' или 'н'")
        
        # Специальные символы
        while True:
            choice = input("4. Специальные символы (!@#$%^&*)? (д/н): ").lower().strip()
            if choice in ['д', 'да', 'y', 'yes', '1']:
                use_special = True
                break
            elif choice in ['н', 'нет', 'n', 'no', '0']:
                use_special = False
                break
            else:
                print("Пожалуйста, введите 'д' или 'н'")
        
        return use_uppercase, use_lowercase, use_digits, use_special
        
    def run(self):
        """Основной цикл программы"""
        self.initialize_database()
        
        # Проверяем наличие файла ключа
        if not os.path.exists(self.key_path):
            print("Файл ключа шифрования отсутствует!")
            print("Система была сброшена. Необходимо создать мастер-пароль заново.")
            self.setup_master_password()  # Создаем мастер-пароль и ключ
            print("Система готова к использованию!")
            # Загружаем созданный ключ
            self.load_key()
        else:
            self.get_or_create_key()
            self.setup_master_password()
            # Проверяем мастер-пароль только если файл ключа существует
            self.verify_master_password()
        
        parser = argparse.ArgumentParser(description="CLI Password Manager")
        subparsers = parser.add_subparsers(dest='command', help='Доступные команды')
        
        # Команда add
        add_parser = subparsers.add_parser('add', help='Добавить новую запись')
        add_parser.add_argument('name', help='Название/откуда')
        add_parser.add_argument('username', help='Логин')
        add_parser.add_argument('password', help='Пароль')
        
        # Команда get
        get_parser = subparsers.add_parser('get', help='Получить пароль по названию')
        get_parser.add_argument('name', help='Название записи')
        
        # Команда list
        subparsers.add_parser('list', help='Показать список всех записей')
        
        # Команда delete
        delete_parser = subparsers.add_parser('delete', help='Удалить запись по названию')
        delete_parser.add_argument('name', help='Название записи')
        
        # Команда new
        new_parser = subparsers.add_parser('new', help='Создать новый пароль')
        new_parser.add_argument('name', help='Название/откуда')
        new_parser.add_argument('username', help='Логин')
        new_parser.add_argument('-l', '--length', type=int, default=16, help='Длина пароля')
        new_parser.add_argument('--no-symbols', action='store_true', help='Без специальных символов')
        
        args = parser.parse_args()
        
        if args.command == 'add':
            self.add_password(args.name, args.username, args.password)
        elif args.command == 'get':
            self.get_password(args.name)
        elif args.command == 'list':
            self.list_passwords()
        elif args.command == 'delete':
            self.delete_password(args.name)
        elif args.command == 'new':
            password = self.generate_password(args.length, not args.no_symbols, True)
            self.add_password(args.name, args.username, password)
            print(f"Сгенерированный пароль: {password}")
        else:
            parser.print_help()
            
    def show_help(self):
        """Показать справку для интерактивного меню"""
        print("=" * 50)
        print("           СПРАВКА - МЕНЕДЖЕР ПАРОЛЕЙ")
        print("=" * 50)
        print()
        print("ОСНОВНЫЕ ФУНКЦИИ:")
        print("1. Добавить пароль - сохранить новый пароль")
        print("2. Получить пароль - найти и показать сохраненный пароль")
        print("3. Показать все пароли - список всех сохраненных записей")
        print("4. Сгенерировать пароль - создать надежный пароль")
        print("5. Удалить пароль - удалить сохраненную запись")
        print()
        print("БЕЗОПАСНОСТЬ:")
        print("- Все пароли шифруются с помощью Fernet")
        print("- Мастер-пароль хешируется с SHA-256")
        print("- Ключ шифрования хранится в файле .key")
        print("- База данных: passwords.db")
        print()
        print("ГЕНЕРАЦИЯ ПАРОЛЕЙ:")
        print("- Длина: 16 символов (по умолчанию)")
        print("- Символы: заглавные, строчные, цифры, спецсимволы")
        print("- Настраиваемая длина пароля")
        print()
        print("ВАЖНО:")
        print("- Не удаляйте файл .key - потеряете доступ к паролям")
        print("- Запомните мастер-пароль - восстановление невозможно")
        print("- Регулярно создавайте резервные копии")
        print("=" * 50)

    def run_interactive(self):
        """Интерактивный режим работы"""
        print("=" * 50)
        print("        МЕНЕДЖЕР ПАРОЛЕЙ - ИНТЕРАКТИВНЫЙ РЕЖИМ")
        print("=" * 50)
        
        while True:
            print("\nДоступные команды:")
            print("1. add - добавить пароль")
            print("2. get - получить пароль")
            print("3. list - показать все пароли")
            print("4. delete - удалить пароль")
            print("5. generate - сгенерировать пароль")
            print("6. help - справка")
            print("7. exit - выход")
            
            choice = input("\nВведите команду: ").strip().lower()
            
            # Поддержка цифровых команд
            if choice == "1":
                choice = "add"
            elif choice == "2":
                choice = "get"
            elif choice == "3":
                choice = "list"
            elif choice == "4":
                choice = "delete"
            elif choice == "5":
                choice = "generate"
            elif choice == "6":
                choice = "help"
            elif choice == "7":
                choice = "exit"
            
            if choice == "add":
                name = input("Введите название: ")
                username = input("Введите логин: ")
                password = input("Введите пароль: ")
                self.add_password(name, username, password)
                
            elif choice == "get":
                name = input("Введите название: ")
                self.get_password(name)
                
            elif choice == "list":
                self.list_passwords()
                
            elif choice == "delete":
                name = input("Введите название: ")
                self.delete_password(name)
                
            elif choice == "generate":
                try:
                    length = int(input("Введите длину пароля (по умолчанию 16): ") or "16")
                    use_uppercase, use_lowercase, use_digits, use_special = self.get_password_settings()
                    password = self.generate_password(length, True, True, use_uppercase, use_lowercase, use_digits, use_special)
                    print(f"Пароль сгенерирован без похожих символов: {password}")
                except ValueError as e:
                    print(f"Ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка: {e}")
                    
            elif choice == "help":
                self.show_help()
                
            elif choice == "exit":
                print("Выход из программы.")
                break
                
            else:
                print("Неизвестная команда. Попробуйте снова.")

    def close(self):
        """Закрытие соединения с базой данных"""
        if self.conn:
            self.conn.close()


def main():
    """Главная функция"""
    try:
        manager = PasswordManager()
        manager.initialize_database()
        manager.setup_master_password()
        manager.verify_master_password()
        
        # Проверяем, есть ли аргументы командной строки
        if len(sys.argv) > 1:
            # CLI режим
            manager.run_cli()
        else:
            # Интерактивный режим (только если поддерживается)
            try:
                manager.run_interactive()
            except EOFError:
                print("\nИнтерактивный режим не поддерживается в этой среде.")
                print("Используйте аргументы командной строки:")
                print("python password_manager.py add <name> <username> <password>")
                print("python password_manager.py get <name>")
                print("python password_manager.py list")
                print("python password_manager.py delete <name>")
                print("python password_manager.py generate <length>")
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем.")
    except Exception as e:
        print(f"Ошибка: {e}")
    finally:
        if 'manager' in locals():
            manager.close()


if __name__ == "__main__":
    main()