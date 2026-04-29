#!/usr/bin/env python3
"""
Визуализация данных курса KRW/RUB
Без использования pandas (только стандартные библиотеки + matplotlib)
"""

import json
import subprocess
import matplotlib.pyplot as plt
from datetime import datetime
from collections import defaultdict

print("Загрузка данных из HDFS...")

# Скачиваем данные из HDFS
result = subprocess.run(
    "hdfs dfs -cat /user/cloudera/analytics/input/msg_*.json 2>/dev/null",
    shell=True, capture_output=True, text=True
)

data = []
for line in result.stdout.strip().split('\n'):
    if line.strip():
        try:
            data.append(json.loads(line))
        except:
            pass

if not data:
    print("Ошибка: Нет данных в HDFS!")
    print("Убедитесь, что данные скопированы в /user/cloudera/analytics/input/")
    exit(1)

# Сортируем по дате
data.sort(key=lambda x: x['date'])

# Конвертируем даты
dates = [datetime.strptime(d['date'], '%Y-%m-%d') for d in data]
rates = [d['rate'] for d in data]

# Получаем года
years = list(set([d['date'][:4] for d in data]))
years.sort()

# Статистика по годам
yearly_data = defaultdict(list)
for d in data:
    year = d['date'][:4]
    yearly_data[year].append(d['rate'])

print(f"Загружено записей: {len(data)}")
print(f"Период: с {dates[0].date()} по {dates[-1].date()}")
print("\nСоздание графиков...")

# Настройка стиля
plt.style.use('default')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

# ============================================
# График 1: Динамика курса за весь период
# ============================================
plt.figure(figsize=(14, 6))
plt.plot(dates, rates, linewidth=0.7, color='steelblue')
avg_rate = sum(rates) / len(rates)
plt.title('KRW/RUB Exchange Rate Dynamics (2010-2026)', fontsize=14, fontweight='bold')
plt.xlabel('Date', fontsize=12)
plt.ylabel('Exchange Rate (RUB per 1 KRW)', fontsize=12)
plt.grid(True, alpha=0.3)
plt.axhline(y=avg_rate, color='red', linestyle='--', linewidth=1, label=f'Average: {avg_rate:.4f}')
plt.legend()
plt.tight_layout()
plt.savefig('01_krw_dynamics.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✓ График 1: Динамика курса")

# ============================================
# График 2: Распределение курсов (гистограмма)
# ============================================
plt.figure(figsize=(12, 6))
plt.hist(rates, bins=50, color='steelblue', edgecolor='black', alpha=0.7)
plt.title('Distribution of KRW/RUB Exchange Rates', fontsize=14, fontweight='bold')
plt.xlabel('Exchange Rate (RUB per 1 KRW)', fontsize=12)
plt.ylabel('Frequency', fontsize=12)
plt.grid(True, alpha=0.3)

# Вычисляем медиану
sorted_rates = sorted(rates)
median_rate = sorted_rates[len(sorted_rates)//2]

plt.axvline(x=avg_rate, color='red', linestyle='--', linewidth=1.5, label=f'Mean: {avg_rate:.4f}')
plt.axvline(x=median_rate, color='green', linestyle='--', linewidth=1.5, label=f'Median: {median_rate:.4f}')
plt.legend()
plt.tight_layout()
plt.savefig('02_krw_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✓ График 2: Распределение курсов")

# ============================================
# График 3: Средний курс по годам с min/max
# ============================================
year_y = []
year_min = []
year_max = []
year_avg = []

for year in years:
    year_rates = yearly_data[year]
    year_y.append(int(year))
    year_min.append(min(year_rates))
    year_max.append(max(year_rates))
    year_avg.append(sum(year_rates) / len(year_rates))

fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(year_y, year_avg, 'o-', color='steelblue', linewidth=2, markersize=6, label='Average Rate')
ax.fill_between(year_y, year_min, year_max, alpha=0.3, color='steelblue', label='Min-Max Range')
ax.set_title('Annual KRW/RUB Exchange Rate Statistics', fontsize=14, fontweight='bold')
ax.set_xlabel('Year', fontsize=12)
ax.set_ylabel('Exchange Rate (RUB per 1 KRW)', fontsize=12)
ax.grid(True, alpha=0.3)
ax.legend()
ax.set_xticks(year_y)
ax.set_xticklabels(year_y, rotation=45)
plt.tight_layout()
plt.savefig('03_krw_yearly_stats.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✓ График 3: Годовая статистика с min-max диапазоном")

# ============================================
# График 4: Ящик с усами (Box plot) по годам
# ============================================
plt.figure(figsize=(16, 6))
data_by_year = [yearly_data[year] for year in years]

bp = plt.boxplot(data_by_year, labels=years, patch_artist=True,
                  medianprops=dict(linewidth=2, color='red'),
                  whiskerprops=dict(linewidth=1),
                  capprops=dict(linewidth=1))

for box in bp['boxes']:
    box.set_facecolor('steelblue')
    box.set_alpha(0.7)

plt.title('Distribution of KRW/RUB Exchange Rates by Year (Box Plot)', fontsize=14, fontweight='bold')
plt.xlabel('Year', fontsize=12)
plt.ylabel('Exchange Rate (RUB per 1 KRW)', fontsize=12)
plt.xticks(rotation=45)
plt.grid(True, alpha=0.3, axis='y')
plt.tight_layout()
plt.savefig('04_krw_boxplot.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✓ График 4: Box plot по годам")

# ============================================
# Дополнительный график: 2022 год
# ============================================
data_2022 = [d for d in data if d['date'].startswith('2022')]
if data_2022:
    dates_2022 = [datetime.strptime(d['date'], '%Y-%m-%d') for d in data_2022]
    rates_2022 = [d['rate'] for d in data_2022]
    
    plt.figure(figsize=(14, 6))
    plt.plot(dates_2022, rates_2022, linewidth=1.5, color='darkred')
    avg_2022 = sum(rates_2022) / len(rates_2022)
    plt.title('KRW/RUB Exchange Rate in 2022 (Crisis Period)', fontsize=14, fontweight='bold')
    plt.xlabel('Date', fontsize=12)
    plt.ylabel('Exchange Rate (RUB per 1 KRW)', fontsize=12)
    plt.axhline(y=avg_2022, color='blue', linestyle='--', linewidth=1, label=f'Average: {avg_2022:.4f}')
    plt.axvline(x=datetime(2022, 2, 24), color='orange', linestyle='--', linewidth=1.5, label='Feb 24, 2022')
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig('05_krw_2022_crisis.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ Дополнительный график: Кризис 2022 года")

# Ключевые статистики
min_rate = min(rates)
max_rate = max(rates)
min_date = data[rates.index(min_rate)]['date']
max_date = data[rates.index(max_rate)]['date']

# Сохраняем отчёт
with open('report_stats.txt', 'w') as f:
    f.write("="*50 + "\n")
    f.write("КЛЮЧЕВЫЕ СТАТИСТИКИ ПО КУРСУ KRW/RUB\n")
    f.write("="*50 + "\n\n")
    f.write(f"Общее количество записей: {len(data)}\n")
    f.write(f"Период: {dates[0].date()} - {dates[-1].date()}\n")
    f.write(f"Минимальный курс: {min_rate:.6f} ({min_date})\n")
    f.write(f"Максимальный курс: {max_rate:.6f} ({max_date})\n")
    f.write(f"Средний курс: {avg_rate:.6f}\n")
    f.write(f"Медианный курс: {median_rate:.6f}\n")

print("\n" + "="*50)
print("Все графики сохранены в папке:")
print("/media/sf_papka_claudera/bigdata_project/visualization/")
print("\nСозданные файлы:")
for f in sorted(os.listdir('.')):
    if f.endswith('.png'):
        print(f"  - {f}")
print("="*50)

# Вывод статистик
print("\n📊 КЛЮЧЕВЫЕ СТАТИСТИКИ:")
print(f"  Общее количество записей: {len(data)}")
print(f"  Период: {dates[0].date()} - {dates[-1].date()}")
print(f"  Минимальный курс: {min_rate:.6f} ({min_date})")
print(f"  Максимальный курс: {max_rate:.6f} ({max_date})")
print(f"  Средний курс: {avg_rate:.6f}")
print(f"  Медианный курс: {median_rate:.6f}")
