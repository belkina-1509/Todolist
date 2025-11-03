# Password Manager

CLI-приложение для безопасного хранения паролей с шифрованием.

## Возможности

- 🔐 Безопасное хранение паролей с шифрованием
- 🔑 Мастер-пароль для защиты данных
- 📝 Добавление, просмотр и удаление паролей
- 🎲 Генерация надежных паролей
- 💾 Локальное хранение в SQLite

## Установка

1. Убедитесь, что у вас установлен Python 3.7+
2. Создайте виртуальное окружение:
   ```bash
   python -m venv password_manager_env
   ```
3. Активируйте виртуальное окружение:
   - Windows: `password_manager_env\Scripts\activate`
   - Linux/Mac: `source password_manager_env/bin/activate`
4. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

## Использование

### Быстрый старт

1. **Первый запуск:**
   - Запустите `first_run.bat`
   - Создайте мастер-пароль
   - Запустите `password_manager_menu.bat` для интерактивного меню

2. **Интерактивное меню:**
   - Запустите `password_manager_menu.bat`
   - Введите номер действия (1-7)
   - Следуйте инструкциям на экране

3. **Отдельные команды:**
   - `add_password.bat` - Добавить пароль
   - `get_password.bat` - Получить пароль
   - `list_passwords.bat` - Список паролей
   - `generate_password.bat` - Генерация пароля
   - `delete_password.bat` - Удалить пароль

### Bat-файлы

- `password_manager_menu.bat` - Интерактивное главное меню (русский язык)
- `first_run.bat` - Первый запуск и настройка
- `password_manager.bat` - Прямой запуск программы
- `add_password.bat` - Добавить пароль
- `get_password.bat` - Получить пароль
- `list_passwords.bat` - Список паролей
- `generate_password.bat` - Генерация пароля
- `delete_password.bat` - Удалить пароль

### CLI команды

```bash
# Добавить пароль
python password_manager.py add

# Получить пароль
python password_manager.py get

# Список паролей
python password_manager.py list

# Генерация пароля
python password_manager.py new

# Удалить пароль
python password_manager.py delete

# Справка
python password_manager.py --help
```

## Безопасность

- Все пароли шифруются с помощью Fernet
- Ключ шифрования хранится локально в файле `.key`
- Мастер-пароль хешируется с помощью SHA-256
- Данные хранятся в локальной базе SQLite

## Файлы

- `password_manager.py` - Основная программа
- `passwords.db` - База данных паролей
- `.key` - Ключ шифрования
- `requirements.txt` - Зависимости

## Требования

- Python 3.7+
- cryptography
- sqlite3 (встроенный)

## Лицензия

MIT License