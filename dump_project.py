#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт для полного дампа Django проекта.
Собирает все важные файлы проекта для диагностики проблем.
"""

import os
import sys
import json
from datetime import datetime
from pathlib import Path

# Расширения файлов, которые нужно собирать
EXTENSIONS = {
    '.py': 'Python',
    '.html': 'HTML',
    '.css': 'CSS',
    '.js': 'JavaScript',
    '.txt': 'Text',
    '.json': 'JSON',
    '.md': 'Markdown',
    '.sql': 'SQL',
}

# Папки, которые нужно исключить
EXCLUDE_DIRS = {
    '__pycache__',
    '.venv',
    'venv',
    'env',
    '.git',
    'migrations',
    '__pycache__',
    'staticfiles',
    'media',
    '.idea',
    '.vscode',
}

# Файлы, которые нужно исключить
EXCLUDE_FILES = {
    'db.sqlite3',
    'dump_project.py',
    'output.txt',
    '*.pyc',
    '*.pyo',
    '*.so',
    '*.dll',
    '*.exe',
}

def should_exclude_dir(dirname):
    """Проверяет, нужно ли исключить директорию"""
    return dirname in EXCLUDE_DIRS or dirname.startswith('.') or dirname.endswith('__pycache__')

def should_exclude_file(filename):
    """Проверяет, нужно ли исключить файл"""
    if filename in EXCLUDE_FILES:
        return True
    for pattern in EXCLUDE_FILES:
        if pattern.startswith('*') and filename.endswith(pattern[1:]):
            return True
    return False

def get_file_content(filepath):
    """Безопасно читает содержимое файла"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(filepath, 'r', encoding='cp1251') as f:
                return f.read()
        except:
            return "[BINARY FILE - CANNOT READ]"
    except Exception as e:
        return f"[ERROR READING FILE: {str(e)}]"

def get_project_info():
    """Собирает информацию о проекте"""
    info = {
        'python_version': sys.version,
        'current_directory': os.getcwd(),
        'files_found': [],
        'project_structure': {},
        'timestamp': datetime.now().isoformat()
    }
    
    # Проверяем установленные пакеты
    try:
        import subprocess
        result = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], 
                              capture_output=True, text=True)
        info['installed_packages'] = result.stdout.split('\n')
    except:
        info['installed_packages'] = ['Could not get packages list']
    
    return info

def scan_directory(start_path, relative_path=""):
    """Рекурсивно сканирует директорию и собирает файлы"""
    result = []
    
    try:
        for item in os.listdir(start_path):
            item_path = os.path.join(start_path, item)
            rel_path = os.path.join(relative_path, item) if relative_path else item
            
            if os.path.isdir(item_path):
                if should_exclude_dir(item):
                    continue
                result.extend(scan_directory(item_path, rel_path))
            else:
                if should_exclude_file(item):
                    continue
                
                ext = os.path.splitext(item)[1].lower()
                if ext in EXTENSIONS or item in ['manage.py', 'requirements.txt']:
                    result.append({
                        'path': rel_path,
                        'extension': ext,
                        'size': os.path.getsize(item_path),
                        'content': get_file_content(item_path),
                        'type': EXTENSIONS.get(ext, 'Unknown')
                    })
    except PermissionError:
        pass
    
    return result

def create_tree_structure(start_path, prefix=""):
    """Создает дерево директорий проекта"""
    tree = []
    try:
        items = sorted([item for item in os.listdir(start_path) 
                       if not should_exclude_dir(item) and not item.startswith('.')])
        
        for i, item in enumerate(items):
            item_path = os.path.join(start_path, item)
            is_last = i == len(items) - 1
            
            if os.path.isdir(item_path) and item not in EXCLUDE_DIRS and not item.startswith('__'):
                tree.append(f"{prefix}{'└── ' if is_last else '├── '}{item}/")
                tree.extend(create_tree_structure(item_path, prefix + ('    ' if is_last else '│   ')))
            else:
                if not should_exclude_file(item):
                    tree.append(f"{prefix}{'└── ' if is_last else '├── '}{item}")
    except PermissionError:
        pass
    
    return tree

def generate_report(files, project_info, tree):
    """Генерирует полный отчет"""
    report = []
    
    # Заголовок
    report.append("=" * 100)
    report.append("📦 ПОЛНЫЙ ДАМП DJANGO ПРОЕКТА")
    report.append("=" * 100)
    report.append(f"📅 Время: {project_info['timestamp']}")
    report.append(f"🐍 Python: {project_info['python_version'].split()[0]}")
    report.append(f"📁 Директория: {project_info['current_directory']}")
    report.append("")
    
    # Установленные пакеты
    report.append("=" * 100)
    report.append("📦 УСТАНОВЛЕННЫЕ ПАКЕТЫ")
    report.append("=" * 100)
    for package in project_info['installed_packages']:
        if package.strip():
            report.append(f"  {package}")
    report.append("")
    
    # Структура проекта
    report.append("=" * 100)
    report.append("🌲 СТРУКТУРА ПРОЕКТА")
    report.append("=" * 100)
    report.append(f"PPpr/")
    for line in tree:
        report.append(line)
    report.append("")
    
    # Содержимое файлов
    report.append("=" * 100)
    report.append("📄 СОДЕРЖИМОЕ ФАЙЛОВ")
    report.append("=" * 100)
    report.append("")
    
    # Группируем файлы по типу
    files_by_type = {}
    for file in files:
        file_type = file['type']
        if file_type not in files_by_type:
            files_by_type[file_type] = []
        files_by_type[file_type].append(file)
    
    for file_type, type_files in files_by_type.items():
        report.append(f"\n{'=' * 100}")
        report.append(f"🔧 {file_type.upper()} ФАЙЛЫ")
        report.append(f"{'=' * 100}\n")
        
        for file in type_files:
            report.append(f"\n{'─' * 100}")
            report.append(f"📁 Файл: {file['path']}")
            report.append(f"📏 Размер: {file['size']} байт")
            report.append(f"{'─' * 100}")
            report.append(file['content'])
            report.append("")
    
    return "\n".join(report)

def main():
    """Основная функция"""
    print("🚀 Запуск скрипта дампа Django проекта...")
    print("📁 Сканирование директорий...")
    
    # Собираем информацию
    project_info = get_project_info()
    
    # Сканируем файлы
    files = scan_directory(os.getcwd())
    print(f"✅ Найдено файлов: {len(files)}")
    
    # Создаем структуру
    tree = create_tree_structure(os.getcwd())
    
    # Генерируем отчет
    print("📝 Генерация отчета...")
    report = generate_report(files, project_info, tree)
    
    # Сохраняем в файл
    output_file = f"project_dump_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✅ Дамп сохранен в файл: {output_file}")
    print(f"📊 Размер файла: {os.path.getsize(output_file)} байт")
    print("\n📋 Инструкция:")
    print("1. Открой файл project_dump_*.txt")
    print("2. Скопируй всё содержимое")
    print("3. Отправь мне в чат")
    print("4. Я проанализирую и найду проблемы")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")
        import traceback
        traceback.print_exc()
    
    input("\nНажми Enter для выхода...")