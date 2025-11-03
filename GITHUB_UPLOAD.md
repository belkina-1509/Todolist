# Инструкция по загрузке проекта на GitHub

## Шаг 1: Подготовка проекта

1. Убедитесь, что все нужные файлы сохранены
2. Файл `.gitignore` уже создан и исключает ненужные файлы (базы данных, виртуальные окружения, кеш)

## Шаг 2: Добавление файлов в Git

Откройте терминал в папке проекта и выполните:

```bash
# Очистить staging area от старых записей
git reset

# Добавить все файлы проекта
git add .

# Проверить, что будет загружено
git status
```

## Шаг 3: Создание первого коммита

```bash
git commit -m "Initial commit: Добавлены проекты Python"
```

## Шаг 4: Создание репозитория на GitHub

1. Зайдите на [GitHub.com](https://github.com)
2. Нажмите кнопку **"+"** в правом верхнем углу
3. Выберите **"New repository"**
4. Заполните:
   - **Repository name**: например `python-projects`
   - **Description**: описание вашего проекта (опционально)
   - Выберите **Public** или **Private**
   - **НЕ** добавляйте README, .gitignore или license (у вас уже есть файлы)
5. Нажмите **"Create repository"**

## Шаг 5: Подключение локального репозитория к GitHub

После создания репозитория GitHub покажет инструкции. Выполните:

```bash
# Замените YOUR_USERNAME на ваш GitHub username
# Замените python-projects на название вашего репозитория

git remote add origin https://github.com/YOUR_USERNAME/python-projects.git
git branch -M main
git push -u origin main
```

## Шаг 6: Авторизация

При первом push GitHub может попросить авторизоваться:
- Если используете HTTPS, потребуется Personal Access Token
- Если используете SSH, настройте SSH ключи

### Создание Personal Access Token (для HTTPS):

1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token (classic)
3. Выберите права: `repo` (полный доступ к репозиториям)
4. Скопируйте токен (он покажется только один раз!)
5. При `git push` используйте токен вместо пароля

## Альтернативный способ: через GitHub Desktop

Если командная строка кажется сложной:

1. Установите [GitHub Desktop](https://desktop.github.com/)
2. File → Add local repository → выберите папку проекта
3. Введите описание коммита и нажмите "Commit to main"
4. Publish repository → выберите название и видимость
5. Нажмите "Publish repository"

## Полезные команды Git

```bash
# Посмотреть статус изменений
git status

# Посмотреть историю коммитов
git log

# Добавить изменения в следующий коммит
git add <имя_файла>

# Создать коммит
git commit -m "Описание изменений"

# Отправить изменения на GitHub
git push

# Получить изменения с GitHub
git pull
```

## Если что-то пошло не так

```bash
# Отменить последний коммит (если не отправили на GitHub)
git reset --soft HEAD~1

# Отменить изменения в файле
git restore <имя_файла>

# Посмотреть, что изменилось
git diff
```

