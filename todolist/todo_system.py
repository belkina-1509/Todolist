"""
Система управления задачами Todo-list
Реализация объектно-ориентированной архитектуры
"""

from datetime import datetime
from typing import List, Optional, Dict
from enum import Enum
import re


class Priority(Enum):
    """Приоритеты задач"""
    LOW = "низкий"
    MEDIUM = "средний"
    HIGH = "высокий"


class Category:
    """Класс для представления категории задач"""
    
    def __init__(self, name: str, color: str = "#000000"):
        """
        Инициализация категории
        
        Args:
            name: название категории
            color: цвет категории (по умолчанию черный)
        """
        self.name = name
        self.color = color
    
    def __repr__(self):
        return f"Category(name='{self.name}', color='{self.color}')"


class Task:
    """Класс для представления задачи"""
    
    def __init__(self, task_id: str, title: str, description: str = "", 
                 priority: Priority = Priority.MEDIUM, 
                 due_date: Optional[datetime] = None,
                 category: Optional[Category] = None):
        """
        Инициализация задачи
        
        Args:
            task_id: уникальный идентификатор задачи
            title: название задачи
            description: описание задачи
            priority: приоритет задачи
            due_date: срок выполнения
            category: категория задачи
        """
        self.task_id = task_id
        self.title = title
        self.description = description
        self.is_done = False
        self.priority = priority
        self.due_date = due_date
        self.created_date = datetime.now()
        self.updated_date = datetime.now()
        self.category = category
    
    def mark_as_done(self):
        """Отметить задачу как выполненную"""
        self.is_done = True
        self.updated_date = datetime.now()
    
    def mark_as_undone(self):
        """Отметить задачу как невыполненную"""
        self.is_done = False
        self.updated_date = datetime.now()
    
    def change_description(self, new_description: str):
        """Изменить описание задачи"""
        self.description = new_description
        self.updated_date = datetime.now()
    
    def change_priority(self, new_priority: Priority):
        """Изменить приоритет задачи"""
        self.priority = new_priority
        self.updated_date = datetime.now()
    
    def change_due_date(self, new_date: Optional[datetime]):
        """Изменить срок выполнения задачи"""
        self.due_date = new_date
        self.updated_date = datetime.now()
    
    def update_title(self, new_title: str):
        """Изменить заголовок задачи"""
        self.title = new_title
        self.updated_date = datetime.now()
    
    def assign_category(self, category: Category):
        """Назначить категорию задаче"""
        self.category = category
        self.updated_date = datetime.now()
    
    def __repr__(self):
        status = "выполнена" if self.is_done else "не выполнена"
        category_name = self.category.name if self.category else "без категории"
        return (f"Task(id='{self.task_id}', title='{self.title}', "
                f"status={status}, priority={self.priority.value}, "
                f"category='{category_name}')")


class Project:
    """Класс для представления проекта"""
    
    def __init__(self, project_id: str, name: str, description: str = ""):
        """
        Инициализация проекта
        
        Args:
            project_id: уникальный идентификатор проекта
            name: название проекта
            description: описание проекта
        """
        self.project_id = project_id
        self.name = name
        self.description = description
        self.tasks: List[Task] = []
        self.created_date = datetime.now()
        self.categories: Dict[str, Category] = {}
    
    def add_task(self, task: Task):
        """Добавить задачу в проект"""
        if task not in self.tasks:
            self.tasks.append(task)
    
    def remove_task(self, task_id: str) -> bool:
        """
        Удалить задачу по ID
        
        Args:
            task_id: идентификатор задачи для удаления
            
        Returns:
            True если задача была удалена, False если не найдена
        """
        for i, task in enumerate(self.tasks):
            if task.task_id == task_id:
                self.tasks.pop(i)
                return True
        return False
    
    def get_task(self, task_id: str) -> Optional[Task]:
        """
        Получить задачу по ID
        
        Args:
            task_id: идентификатор задачи
            
        Returns:
            Объект Task или None если не найдена
        """
        for task in self.tasks:
            if task.task_id == task_id:
                return task
        return None
    
    def get_all_tasks(self) -> List[Task]:
        """Получить все задачи проекта"""
        return self.tasks.copy()
    
    def get_completed_tasks(self) -> List[Task]:
        """Получить выполненные задачи"""
        return [task for task in self.tasks if task.is_done]
    
    def get_pending_tasks(self) -> List[Task]:
        """Получить невыполненные задачи"""
        return [task for task in self.tasks if not task.is_done]
    
    def add_category(self, category_name: str, color: str = "#000000") -> Category:
        """
        Добавить категорию в проект
        
        Args:
            category_name: название категории
            color: цвет категории
            
        Returns:
            Созданный объект Category
        """
        category = Category(category_name, color)
        self.categories[category_name] = category
        return category
    
    def remove_category(self, category_name: str) -> bool:
        """
        Удалить категорию из проекта
        
        Args:
            category_name: название категории для удаления
            
        Returns:
            True если категория была удалена, False если не найдена
        """
        if category_name in self.categories:
            del self.categories[category_name]
            # Удаляем категорию у всех задач, которые её используют
            for task in self.tasks:
                if task.category and task.category.name == category_name:
                    task.category = None
            return True
        return False
    
    def __repr__(self):
        return (f"Project(id='{self.project_id}', name='{self.name}', "
                f"tasks_count={len(self.tasks)}, categories_count={len(self.categories)})")


class ValidationError(Exception):
    """Исключение для ошибок валидации"""
    pass


def validate_user_id(user_id: str) -> None:
    """
    Валидация user_id
    
    Args:
        user_id: идентификатор пользователя для валидации
        
    Raises:
        ValidationError: если user_id не соответствует требованиям
    """
    if not user_id:
        raise ValidationError("user_id не может быть пустым")
    
    if not re.match(r'^[a-zA-Z0-9_]+$', user_id):
        raise ValidationError("user_id может содержать только буквы, цифры и подчеркивания")


def validate_username(username: str) -> None:
    """
    Валидация username
    
    Args:
        username: имя пользователя для валидации
        
    Raises:
        ValidationError: если username не соответствует требованиям
    """
    if not username:
        raise ValidationError("username не может быть пустым")
    
    if len(username) < 2 or len(username) > 50:
        raise ValidationError("username должен быть длиной от 2 до 50 символов")
    
    if not re.match(r'^[a-zA-Zа-яА-Я0-9 ]+$', username):
        raise ValidationError("username может содержать только буквы, цифры и пробелы")


def validate_email(email: str) -> None:
    """
    Валидация email
    
    Args:
        email: email для валидации
        
    Raises:
        ValidationError: если email не соответствует требованиям
    """
    if not email:
        raise ValidationError("email не может быть пустым")
    
    if '@' not in email:
        raise ValidationError("email должен содержать символ @")
    
    parts = email.split('@')
    if len(parts) != 2:
        raise ValidationError("email должен содержать ровно один символ @")
    
    if not parts[0] or not parts[1]:
        raise ValidationError("email должен содержать локальную часть и домен")
    
    if '.' not in parts[1]:
        raise ValidationError("домен email должен содержать точку")


class User:
    """Класс для представления пользователя"""
    
    def __init__(self, user_id: str, username: str, email: str):
        """
        Инициализация пользователя
        
        Args:
            user_id: уникальный идентификатор пользователя
            username: имя пользователя
            email: email пользователя
            
        Raises:
            ValidationError: если данные не прошли валидацию
        """
        # Валидация данных
        validate_user_id(user_id)
        validate_username(username)
        validate_email(email)
        
        self.user_id = user_id
        self.username = username
        self.email = email
        self.projects: List[Project] = []
    
    def create_project(self, name: str, description: str = "") -> Project:
        """
        Создать новый проект
        
        Args:
            name: название проекта
            description: описание проекта
            
        Returns:
            Созданный объект Project
        """
        project_id = f"project_{len(self.projects) + 1}"
        project = Project(project_id, name, description)
        self.projects.append(project)
        return project
    
    def delete_project(self, project_id: str) -> bool:
        """
        Удалить проект по ID
        
        Args:
            project_id: идентификатор проекта для удаления
            
        Returns:
            True если проект был удален, False если не найден
        """
        for i, project in enumerate(self.projects):
            if project.project_id == project_id:
                self.projects.pop(i)
                return True
        return False
    
    def get_project(self, project_id: str) -> Optional[Project]:
        """
        Получить проект по ID
        
        Args:
            project_id: идентификатор проекта
            
        Returns:
            Объект Project или None если не найден
        """
        for project in self.projects:
            if project.project_id == project_id:
                return project
        return None
    
    def list_all_projects(self) -> List[Project]:
        """Получить список всех проектов пользователя"""
        return self.projects.copy()
    
    def search_tasks(self, keyword: str) -> List[Task]:
        """
        Поиск задач по ключевому слову во всех проектах пользователя
        
        Args:
            keyword: ключевое слово для поиска
            
        Returns:
            Список задач, содержащих ключевое слово в названии или описании
        """
        keyword_lower = keyword.lower()
        found_tasks = []
        
        for project in self.projects:
            for task in project.tasks:
                if (keyword_lower in task.title.lower() or 
                    keyword_lower in task.description.lower()):
                    found_tasks.append(task)
        
        return found_tasks
    
    def advanced_search_tasks(self, keyword: Optional[str] = None, 
                             priority: Optional[Priority] = None) -> List[Task]:
        """
        Расширенный поиск задач с фильтрацией по приоритету
        
        Args:
            keyword: ключевое слово для поиска (опционально)
            priority: приоритет для фильтрации (опционально)
            
        Returns:
            Список задач, соответствующих критериям поиска
        """
        found_tasks = []
        keyword_lower = keyword.lower() if keyword else None
        
        for project in self.projects:
            for task in project.tasks:
                # Фильтрация по ключевому слову
                matches_keyword = True
                if keyword_lower:
                    matches_keyword = (keyword_lower in task.title.lower() or 
                                     keyword_lower in task.description.lower())
                
                # Фильтрация по приоритету
                matches_priority = True
                if priority is not None:
                    matches_priority = (task.priority == priority)
                
                # Добавляем задачу если она соответствует всем критериям
                if matches_keyword and matches_priority:
                    found_tasks.append(task)
        
        return found_tasks
    
    def __repr__(self):
        return (f"User(id='{self.user_id}', username='{self.username}', "
                f"email='{self.email}', projects_count={len(self.projects)})")


# ============================================================================
# ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Демонстрация работы системы управления задачами Todo-list")
    print("=" * 60)
    print()
    
    # 1. Создание пользователя
    print("1. Создание пользователя:")
    user = User("user_1", "Иван Петров", "ivan@example.com")
    print(user)
    print()
    
    # 2. Создание проекта
    print("2. Создание проекта 'Веб-разработка':")
    project = user.create_project("Веб-разработка", "Разработка веб-приложения")
    print(project)
    print()
    
    # 3. Добавление категорий в проект
    print("3. Добавление категорий:")
    work_category = project.add_category("Работа", "#FF5733")
    personal_category = project.add_category("Личное", "#33FF57")
    urgent_category = project.add_category("Срочное", "#FF3333")
    print(f"Добавлены категории: {list(project.categories.keys())}")
    print()
    
    # 4. Создание задач
    print("4. Создание задач:")
    
    # Создаем первую задачу
    task1 = Task(
        task_id="task_1",
        title="Настроить базу данных",
        description="Создать схему БД и настроить подключение",
        priority=Priority.HIGH,
        due_date=datetime(2024, 12, 31),
        category=work_category
    )
    project.add_task(task1)
    print(f"   Добавлена задача: {task1}")
    
    # Создаем вторую задачу
    task2 = Task(
        task_id="task_2",
        title="Написать тесты",
        description="Покрыть код unit-тестами",
        priority=Priority.MEDIUM,
        due_date=datetime(2024, 12, 25),
        category=work_category
    )
    project.add_task(task2)
    print(f"   Добавлена задача: {task2}")
    
    # Создаем третью задачу
    task3 = Task(
        task_id="task_3",
        title="Купить подарки",
        description="Приготовиться к новому году",
        priority=Priority.LOW,
        category=personal_category
    )
    project.add_task(task3)
    print(f"   Добавлена задача: {task3}")
    print()
    
    # 5. Работа с задачами
    print("5. Работа с задачами:")
    
    # Отмечаем первую задачу как выполненную
    task1.mark_as_done()
    print(f"   Задача '{task1.title}' отмечена как выполненная")
    
    # Изменяем приоритет второй задачи
    task2.change_priority(Priority.HIGH)
    print(f"   Приоритет задачи '{task2.title}' изменен на {task2.priority.value}")
    
    # Изменяем описание третьей задачи
    task3.change_description("Купить подарки для семьи и друзей к новому году")
    print(f"   Обновлено описание задачи '{task3.title}'")
    print()
    
    # 6. Получение задач по статусу
    print("6. Получение задач по статусу:")
    completed = project.get_completed_tasks()
    pending = project.get_pending_tasks()
    print(f"   Выполненных задач: {len(completed)}")
    for task in completed:
        print(f"      - {task.title}")
    print(f"   Невыполненных задач: {len(pending)}")
    for task in pending:
        print(f"      - {task.title}")
    print()
    
    # 7. Создание второго проекта
    print("7. Создание второго проекта:")
    project2 = user.create_project("Изучение Python", "Повышение квалификации")
    print(project2)
    
    # Добавляем категорию и задачу во второй проект
    study_category = project2.add_category("Учеба", "#3357FF")
    task4 = Task(
        task_id="task_4",
        title="Изучить Django",
        description="Пройти курс по Django framework",
        priority=Priority.HIGH,
        category=study_category
    )
    project2.add_task(task4)
    print(f"   Добавлена задача: {task4}")
    print()
    
    # 8. Поиск задач по ключевому слову
    print("8. Поиск задач по ключевому слову 'база':")
    found_tasks = user.search_tasks("база")
    for task in found_tasks:
        print(f"   Найдено: {task}")
    print()
    
    print("9. Поиск задач по ключевому слову 'подарки':")
    found_tasks = user.search_tasks("подарки")
    for task in found_tasks:
        print(f"   Найдено: {task}")
    print()
    
    # 10. Удаление категории
    print("10. Удаление категории 'Личное':")
    project.remove_category("Личное")
    print(f"   Категории после удаления: {list(project.categories.keys())}")
    print(f"   Категория задачи '{task3.title}': {task3.category}")
    print()
    
    # 11. Удаление задачи
    print("11. Удаление задачи 'Написать тесты':")
    project.remove_task("task_2")
    print(f"   Задачи после удаления:")
    for task in project.get_all_tasks():
        print(f"      - {task.title}")
    print()
    
    # 12. Демонстрация валидации данных
    print("12. Демонстрация валидации данных:")
    print()
    
    # Успешное создание пользователя с валидными данными
    print("   Попытка создания пользователя с валидными данными:")
    try:
        user2 = User("user_2", "Мария Иванова", "maria@example.com")
        print(f"   [OK] Пользователь успешно создан: {user2.username}")
    except ValidationError as e:
        print(f"   [ОШИБКА] Ошибка валидации: {e}")
    print()
    
    # Попытка создания пользователя с невалидным user_id
    print("   Попытка создания пользователя с невалидным user_id (содержит спецсимволы):")
    try:
        invalid_user = User("user-123", "Тест", "test@example.com")
        print(f"   [OK] Пользователь создан: {invalid_user.username}")
    except ValidationError as e:
        print(f"   [ОШИБКА] Ошибка валидации: {e}")
    print()
    
    # Попытка создания пользователя с невалидным username (слишком коротким)
    print("   Попытка создания пользователя с невалидным username (слишком коротким):")
    try:
        invalid_user = User("user_3", "A", "test@example.com")
        print(f"   [OK] Пользователь создан: {invalid_user.username}")
    except ValidationError as e:
        print(f"   [ОШИБКА] Ошибка валидации: {e}")
    print()
    
    # Попытка создания пользователя с невалидным email
    print("   Попытка создания пользователя с невалидным email (без @):")
    try:
        invalid_user = User("user_4", "Тест Тестов", "invalidemail.com")
        print(f"   [OK] Пользователь создан: {invalid_user.username}")
    except ValidationError as e:
        print(f"   [ОШИБКА] Ошибка валидации: {e}")
    print()
    
    # 13. Демонстрация расширенного поиска
    print("13. Демонстрация расширенного поиска:")
    print()
    
    # Добавим еще несколько задач с разными приоритетами
    task5 = Task(
        task_id="task_5",
        title="Срочная задача",
        description="Важная задача высокого приоритета",
        priority=Priority.HIGH,
        category=urgent_category
    )
    project.add_task(task5)
    
    task6 = Task(
        task_id="task_6",
        title="Тестирование базы данных",
        description="Написать интеграционные тесты для БД",
        priority=Priority.MEDIUM,
        category=work_category
    )
    project.add_task(task6)
    print()
    
    # Поиск только по ключевому слову
    print("   Расширенный поиск: только по ключевому слову 'база':")
    results = user.advanced_search_tasks(keyword="база")
    print(f"   Найдено задач: {len(results)}")
    for task in results:
        print(f"      - {task.title} (приоритет: {task.priority.value})")
    print()
    
    # Поиск только по приоритету
    print("   Расширенный поиск: только по приоритету HIGH:")
    results = user.advanced_search_tasks(priority=Priority.HIGH)
    print(f"   Найдено задач: {len(results)}")
    for task in results:
        print(f"      - {task.title} (приоритет: {task.priority.value})")
    print()
    
    # Комбинированный поиск: ключевое слово + приоритет
    print("   Расширенный поиск: ключевое слово 'база' + приоритет MEDIUM:")
    results = user.advanced_search_tasks(keyword="база", priority=Priority.MEDIUM)
    print(f"   Найдено задач: {len(results)}")
    for task in results:
        print(f"      - {task.title} (приоритет: {task.priority.value})")
    print()
    
    # Поиск всех задач с низким приоритетом
    print("   Расширенный поиск: все задачи с приоритетом LOW:")
    results = user.advanced_search_tasks(priority=Priority.LOW)
    print(f"   Найдено задач: {len(results)}")
    for task in results:
        print(f"      - {task.title} (приоритет: {task.priority.value})")
    print()
    
    # Поиск без параметров (вернет все задачи)
    print("   Расширенный поиск: без параметров (все задачи):")
    results = user.advanced_search_tasks()
    print(f"   Найдено задач: {len(results)}")
    for task in results:
        print(f"      - {task.title} (приоритет: {task.priority.value})")
    print()
    
    # 14. Итоговая информация
    print("=" * 60)
    print("ИТОГОВАЯ ИНФОРМАЦИЯ")
    print("=" * 60)
    print(f"Пользователь: {user.username}")
    print(f"Email: {user.email}")
    print(f"Количество проектов: {len(user.projects)}")
    for proj in user.list_all_projects():
        print(f"  - {proj.name}: {len(proj.tasks)} задач, "
              f"{len(proj.categories)} категорий")
    print("=" * 60)

