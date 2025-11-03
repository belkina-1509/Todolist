Основные классы и их взаимодействие
User -- управляет --> Project -- содержит --> Task
                     |
                     +-- содержит --> Category
1. Класс Task (Задача)
Атрибуты:

task_id - уникальный идентификатор задачи

title - название задачи

description - описание задачи

is_done - статус выполнения (True/False)

due_date - срок выполнения

priority - приоритет (низкий, средний, высокий)

created_date - дата создания

updated_date - дата последнего обновления

category - категория задачи

Методы:

mark_as_done() - отметить как выполненную

mark_as_undone() - отметить как невыполненную

change_description(new_description) - изменить описание

change_priority(new_priority) - изменить приоритет

change_due_date(new_date) - изменить срок выполнения

update_title(new_title) - изменить заголовок

assign_category(category) - назначить категорию

2. Класс Project (Проект)
Атрибуты:

project_id - уникальный идентификатор проекта

name - название проекта

description - описание проекта

tasks - список объектов Task

created_date - дата создания

categories - словарь категорий проекта

Методы:

add_task(task) - добавить задачу в проект

remove_task(task_id) - удалить задачу по ID

get_task(task_id) - получить задачу по ID

get_all_tasks() - получить все задачи

get_completed_tasks() - получить выполненные задачи

get_pending_tasks() - получить невыполненные задачи

add_category(category_name) - добавить категорию

remove_category(category_name) - удалить категорию

3. Класс User (Пользователь)
Атрибуты:

user_id - уникальный идентификатор пользователя

username - имя пользователя

email - email

projects - список проектов пользователя

Методы:

create_project(name, description) - создать новый проект

delete_project(project_id) - удалить проект

get_project(project_id) - получить проект по ID

list_all_projects() - получить список всех проектов

search_tasks(keyword) - поиск задач по ключевому слову

4. Класс Category (Категория)
Атрибуты:

name - название категории

color - цвет категории (для визуального отличия)