#!/usr/bin/env python3
import sys

current_year = None
rates = []

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    
    year, rate_str = line.split('\t')
    rate = float(rate_str)
    
    if current_year == year:
        rates.append(rate)
    else:
        if current_year is not None:
            # Вычисляем статистику для предыдущего года
            min_rate = min(rates)
            max_rate = max(rates)
            avg_rate = sum(rates) / len(rates)
            count = len(rates)
            print(f"{current_year}\t{count}\t{min_rate:.6f}\t{max_rate:.6f}\t{avg_rate:.6f}")
        
        current_year = year
        rates = [rate]

# Последний год
if current_year is not None:
    min_rate = min(rates)
    max_rate = max(rates)
    avg_rate = sum(rates) / len(rates)
    count = len(rates)
    print(f"{current_year}\t{count}\t{min_rate:.6f}\t{max_rate:.6f}\t{avg_rate:.6f}")
