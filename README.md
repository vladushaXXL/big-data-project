# Big Data Project: KRW/RUB Exchange Rate Pipeline

## Описание
Проект реализует полный конвейер обработки данных:
- Сбор данных (Web-scraping курса вон с сайта ЦБ РФ)
- Потоковая передача в Kafka
- Сохранение в HDFS
- Аналитика и визуализация

## Структура проекта
bigdata_project/
├── data/ # Исходные данные (CSV)
├── kafka/ # Producer и Consumer
│ ├── batch_producer.py
│ └── consumer_hdfs.py
├── visualization/ # Графики и отчёты
│ ├── krw_data.csv
│ └── krw_analysis.png
└── README.md

## Запуск
1. Запустить Kafka и создать топик `raw-data`
2. Запустить consumer: `python3 consumer_hdfs.py`
3. Запустить producer: `python3 batch_producer.py`
4. Проверить HDFS: `hdfs dfs -ls /user/cloudera/raw_data/`

## Результаты
- Всего записей: 5858
- Период: 2010-01-12 — 2026-01-26 (частично)
- Графики визуализации в `visualization/krw_analysis.png`
## Технологии
- Python 3.6
- Apache Kafka
- HDFS (Hadoop)
- Matplotlib / Pandas
