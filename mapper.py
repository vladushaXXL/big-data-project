#!/usr/bin/env python3
import sys
import json

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        # Парсим JSON
        data = json.loads(line)
        date = data.get('date', '')
        rate = data.get('rate', 0)
        year = date[:4] if date else 'unknown'
        # Выводим: год, курс
        print(f"{year}\t{rate}")
    except:
        pass
