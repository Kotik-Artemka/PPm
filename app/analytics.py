import pandas as pd
import matplotlib.pyplot as plt
import json
import os
from datetime import datetime

# Настройка русского языка в matplotlib
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def load_data():
    # Загружаем данные из JSON файла (консольное приложение)
    if os.path.exists('tasks_data.json'):
        with open('tasks_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        return pd.DataFrame(data)
    return None

def run_analytics():
    print("=" * 60)
    print("📊 АНАЛИЗ ДАННЫХ ПО ЗАДАЧАМ")
    print("=" * 60)
    
    # Загрузка данных
    df = load_data()
    if df is None or df.empty:
        print("\n⚠️ Нет данных для анализа!")
        print("Сначала добавьте задачи через консольное приложение.")
        return
    
    print(f"\n📁 Загружено {len(df)} записей")
    
    # Преобразование дат
    if 'created_at' in df.columns:
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['date'] = df['created_at'].dt.date
    
    # 1. Очистка данных
    print("\n🧹 Очистка данных...")
    initial = len(df)
    df = df.drop_duplicates(subset=['id'])
    df = df.dropna(subset=['title'])
    print(f"Удалено дубликатов: {initial - len(df)}")
    
    # 2. Базовая статистика
    print("\n" + "=" * 60)
    print("📈 БАЗОВАЯ СТАТИСТИКА")
    print("=" * 60)
    
    print(f"\n📌 Всего задач: {len(df)}")
    print(f"📌 Уникальных пользователей: {df['user_id'].nunique() if 'user_id' in df.columns else 1}")
    
    # Статусы
    if 'status' in df.columns:
        print("\n📊 Распределение по статусам:")
        status_counts = df['status'].value_counts()
        for status, count in status_counts.items():
            status_name = {'new': 'Новые', 'in_progress': 'В работе', 'done': 'Выполненные'}.get(status, status)
            print(f"  {status_name}: {count} ({count/len(df)*100:.1f}%)")
    
    # Приоритеты
    if 'priority' in df.columns:
        print("\n🎯 Распределение по приоритетам:")
        priority_counts = df['priority'].value_counts()
        for priority, count in priority_counts.items():
            priority_name = {'high': 'Высокий', 'medium': 'Средний', 'low': 'Низкий'}.get(priority, priority)
            print(f"  {priority_name}: {count} ({count/len(df)*100:.1f}%)")
    
    # Продуктивность
    if 'status' in df.columns:
        done_count = len(df[df['status'] == 'done'])
        print(f"\n✅ Продуктивность: {done_count}/{len(df)} ({done_count/len(df)*100:.1f}% выполнено)")
    
    # 3. Временная динамика
    if 'date' in df.columns:
        print("\n📅 Динамика по датам:")
        daily_counts = df.groupby('date').size().sort_index()
        print(f"  Период: с {daily_counts.index.min()} по {daily_counts.index.max()}")
        print(f"  Максимум задач в день: {daily_counts.max()} ({daily_counts.idxmax()})")
        print(f"  В среднем в день: {daily_counts.mean():.1f} задач")
    
    # 4. Визуализация
    print("\n" + "=" * 60)
    print("🎨 ПОСТРОЕНИЕ ГРАФИКОВ")
    print("=" * 60)
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    fig.suptitle('Анализ задач', fontsize=16, fontweight='bold')
    
    # График 1: Статусы
    if 'status' in df.columns:
        ax1 = axes[0, 0]
        status_counts.plot(kind='bar', ax=ax1, color=['#FF6B6B', '#4ECDC4', '#45B7D1'])
        ax1.set_title('Задачи по статусам', fontsize=12)
        ax1.set_xlabel('Статус')
        ax1.set_ylabel('Количество')
        ax1.tick_params(axis='x', rotation=0)
    
    # График 2: Приоритеты (круговая диаграмма)
    if 'priority' in df.columns:
        ax2 = axes[0, 1]
        colors = {'high': '#FF6B6B', 'medium': '#FFE66D', 'low': '#4ECDC4'}
        priority_counts.plot(kind='pie', ax=ax2, autopct='%1.1f%%', 
                              colors=[colors.get(p, '#95A5A6') for p in priority_counts.index])
        ax2.set_title('Распределение по приоритетам', fontsize=12)
        ax2.set_ylabel('')
    
    # График 3: Динамика по дням
    if 'date' in df.columns and len(daily_counts) > 1:
        ax3 = axes[1, 0]
        daily_counts.plot(kind='line', marker='o', ax=ax3, color='#45B7D1')
        ax3.set_title('Динамика создания задач по дням', fontsize=12)
        ax3.set_xlabel('Дата')
        ax3.set_ylabel('Количество задач')
        ax3.tick_params(axis='x', rotation=45)
    
    # График 4: Статус vs Приоритет (тепловая карта)
    if 'status' in df.columns and 'priority' in df.columns:
        ax4 = axes[1, 1]
        cross_tab = pd.crosstab(df['status'], df['priority'])
        cross_tab.plot(kind='bar', ax=ax4, color=['#4ECDC4', '#FFE66D', '#FF6B6B'])
        ax4.set_title('Статус по приоритетам', fontsize=12)
        ax4.set_xlabel('Статус')
        ax4.set_ylabel('Количество')
        ax4.legend(title='Приоритет', labels=['Низкий', 'Средний', 'Высокий'])
        ax4.tick_params(axis='x', rotation=0)
    
    plt.tight_layout()
    plt.show()
    
    # 5. Аналитический отчет
    print("\n" + "=" * 60)
    print("📄 АНАЛИТИЧЕСКИЙ ОТЧЕТ")
    print("=" * 60)
    
    # Какие приоритеты забивают систему
    if 'priority' in df.columns and 'status' in df.columns:
        pending = df[df['status'] != 'done']
        if not pending.empty:
            top_priority = pending['priority'].value_counts()
            print(f"\n🔴 Зависшие задачи (не выполнены):")
            for priority, count in top_priority.items():
                priority_name = {'high': 'Высокий', 'medium': 'Средний', 'low': 'Низкий'}.get(priority, priority)
                print(f"  {priority_name}: {count}")
            
            if 'high' in top_priority.index and top_priority['high'] > 0:
                print(f"\n⚠️ Проблема: Высокоприоритетные задачи ({top_priority.get('high', 0)}) часто зависают!")
    
    # Пик нагрузки
    if 'date' in df.columns and len(daily_counts) > 0:
        peak_date = daily_counts.idxmax()
        peak_count = daily_counts.max()
        print(f"\n📈 Пик нагрузки: {peak_date} ({peak_count} задач)")
    
    print("\n" + "=" * 60)
    print("💡 РЕКОМЕНДАЦИИ:")
    print("=" * 60)
    
    if 'priority' in df.columns and 'status' in df.columns:
        high_not_done = len(df[(df['priority'] == 'high') & (df['status'] != 'done')])
        if high_not_done > len(df) * 0.2:
            print("• Увеличьте ресурсы на выполнение высокоприоритетных задач")
    
    if 'status' in df.columns:
        completion_rate = len(df[df['status'] == 'done']) / len(df) * 100
        if completion_rate < 50:
            print("• Низкий процент выполнения задач (<50%), пересмотрите планирование")
        elif completion_rate > 80:
            print("• Отличная продуктивность! Поддерживайте темп")
    
    print("• Регулярно пересматривайте зависшие задачи")
    print("• Распределяйте нагрузку равномерно по дням недели")

if __name__ == "__main__":
    run_analytics()