import json
import os
from datetime import datetime

DATA_FILE = 'tasks_data.json'

def load_tasks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)

def add_task(tasks):
    print("\n=== Добавление задачи ===")
    title = input("Название: ").strip()
    if not title:
        print("Ошибка: название не может быть пустым")
        return
    
    priority = input("Приоритет (low/medium/high): ").strip().lower()
    while priority not in ['low', 'medium', 'high']:
        priority = input("Ошибка! Введите low/medium/high: ")
    
    task = {
        "id": max([t["id"] for t in tasks], default=0) + 1,
        "title": title,
        "status": "new",
        "priority": priority,
        "created_at": datetime.now().isoformat(),
        "completed_at": None
    }
    tasks.append(task)
    save_tasks(tasks)
    print(f"✓ Задача '{title}' добавлена (ID: {task['id']})")

def list_tasks(tasks):
    print("\n=== Список задач ===")
    if not tasks:
        print("Нет задач")
        return
    
    for t in tasks:
        status_icon = "🆕" if t['status'] == 'new' else "⚙️" if t['status'] == 'in_progress' else "✅"
        priority_icon = "🔴" if t['priority'] == 'high' else "🟡" if t['priority'] == 'medium' else "🟢"
        print(f"[{t['id']}] {status_icon} {t['title']} {priority_icon} ({t['priority']})")

def edit_task(tasks):
    print("\n=== Редактирование задачи ===")
    task_id = input("ID задачи: ").strip()
    if not task_id.isdigit():
        print("Ошибка: введите число")
        return
    
    task = next((t for t in tasks if t['id'] == int(task_id)), None)
    if not task:
        print("Задача не найдена")
        return
    
    print(f"Редактируем: {task['title']}")
    new_title = input(f"Новое название (было: {task['title']}): ").strip()
    if new_title:
        task['title'] = new_title
    
    new_priority = input(f"Новый приоритет (было: {task['priority']}): ").strip().lower()
    if new_priority in ['low', 'medium', 'high']:
        task['priority'] = new_priority
    
    save_tasks(tasks)
    print("✓ Задача обновлена")

def delete_task(tasks):
    print("\n=== Удаление задачи ===")
    task_id = input("ID задачи: ").strip()
    if not task_id.isdigit():
        print("Ошибка: введите число")
        return
    
    task = next((t for t in tasks if t['id'] == int(task_id)), None)
    if not task:
        print("Задача не найдена")
        return
    
    confirm = input(f"Удалить '{task['title']}'? (y/n): ").lower()
    if confirm == 'y':
        tasks[:] = [t for t in tasks if t['id'] != int(task_id)]
        save_tasks(tasks)
        print("✓ Задача удалена")

def filter_by_status(tasks):
    print("\n=== Фильтр по статусу ===")
    status = input("Статус (new/in_progress/done): ").strip().lower()
    filtered = [t for t in tasks if t['status'] == status]
    
    if not filtered:
        print("Нет задач с таким статусом")
    else:
        for t in filtered:
            print(f"[{t['id']}] {t['title']} — {t['priority']}")

def search_tasks(tasks):
    print("\n=== Поиск задач ===")
    keyword = input("Ключевое слово: ").strip().lower()
    found = [t for t in tasks if keyword in t['title'].lower() or keyword in t.get('description', '').lower()]
    
    if not found:
        print("Ничего не найдено")
    else:
        print(f"Найдено {len(found)} задач:")
        for t in found:
            print(f"[{t['id']}] {t['title']}")

def statistics(tasks):
    print("\n=== Статистика ===")
    total = len(tasks)
    if total == 0:
        print("Нет данных")
        return
    
    new = len([t for t in tasks if t['status'] == 'new'])
    in_progress = len([t for t in tasks if t['status'] == 'in_progress'])
    done = len([t for t in tasks if t['status'] == 'done'])
    
    high = len([t for t in tasks if t['priority'] == 'high'])
    medium = len([t for t in tasks if t['priority'] == 'medium'])
    low = len([t for t in tasks if t['priority'] == 'low'])
    
    print(f"📊 Всего задач: {total}")
    print(f"  🆕 Новых: {new} ({new/total*100:.1f}%)")
    print(f"  ⚙️ В работе: {in_progress} ({in_progress/total*100:.1f}%)")
    print(f"  ✅ Выполнено: {done} ({done/total*100:.1f}%)")
    print(f"\n🎯 По приоритетам:")
    print(f"  🔴 Высокий: {high} ({high/total*100:.1f}%)")
    print(f"  🟡 Средний: {medium} ({medium/total*100:.1f}%)")
    print(f"  🟢 Низкий: {low} ({low/total*100:.1f}%)")

def change_status(tasks):
    print("\n=== Изменение статуса ===")
    task_id = input("ID задачи: ").strip()
    if not task_id.isdigit():
        print("Ошибка: введите число")
        return
    
    task = next((t for t in tasks if t['id'] == int(task_id)), None)
    if not task:
        print("Задача не найдена")
        return
    
    print(f"Текущий статус: {task['status']}")
    new_status = input("Новый статус (new/in_progress/done): ").strip().lower()
    if new_status in ['new', 'in_progress', 'done']:
        task['status'] = new_status
        if new_status == 'done':
            task['completed_at'] = datetime.now().isoformat()
        save_tasks(tasks)
        print("✓ Статус обновлен")
    else:
        print("Ошибка: неверный статус")

def console_main():
    tasks = load_tasks()
    print("=" * 50)
    print("📋 КОНСОЛЬНОЕ ПРИЛОЖЕНИЕ TO-DO")
    print("=" * 50)
    
    while True:
        print("\n" + "-" * 30)
        print("1. ➕ Добавить задачу")
        print("2. 📋 Список задач")
        print("3. ✏️ Редактировать задачу")
        print("4. 🗑️ Удалить задачу")
        print("5. 🔍 Фильтр по статусу")
        print("6. 🔎 Поиск задач")
        print("7. 📊 Статистика")
        print("8. 🔄 Изменить статус")
        print("0. 🚪 Выход")
        print("-" * 30)
        
        choice = input("Выберите действие: ").strip()
        
        if choice == '1':
            add_task(tasks)
        elif choice == '2':
            list_tasks(tasks)
        elif choice == '3':
            edit_task(tasks)
        elif choice == '4':
            delete_task(tasks)
        elif choice == '5':
            filter_by_status(tasks)
        elif choice == '6':
            search_tasks(tasks)
        elif choice == '7':
            statistics(tasks)
        elif choice == '8':
            change_status(tasks)
        elif choice == '0':
            print("\n👋 До свидания!")
            break
        else:
            print("Ошибка: неверный выбор")

if __name__ == "__main__":
    console_main()