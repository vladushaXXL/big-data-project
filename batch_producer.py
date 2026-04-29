#!/usr/bin/env python3
import os
import json
import csv
import time
import logging
from datetime import datetime
from kafka import KafkaProducer
from kafka.errors import KafkaError

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092'
TOPIC = 'raw-data'
CSV_PATH = '/media/sf_papka_claudera/bigdata_project/data/krw_exchange_rates.csv'

def create_producer():
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None
        )
        logger.info("Connected to Kafka")
        return producer
    except Exception as e:
        logger.error(f"Failed to create producer: {e}")
        return None

def main():
    logger.info("Starting Batch Producer...")
    
    if not os.path.exists(CSV_PATH):
        logger.error(f"CSV not found: {CSV_PATH}")
        return
    
    producer = create_producer()
    if not producer:
        return
    
    with open(CSV_PATH, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        count = 0
        for row in reader:
            message = {
                "source": "batch",
                "date": row['date'],
                "rate": float(row['rate']),
                "currency": "KRW",
                "timestamp": datetime.now().isoformat()
            }
            try:
                producer.send(TOPIC, key="source_batch", value=message).get(timeout=5)
                count += 1
                if count % 100 == 0:
                    logger.info(f"Sent {count} records")
            except KafkaError as e:
                logger.error(f"Send error: {e}")
    
    producer.flush()
    producer.close()
    logger.info(f"Done! Sent {count} records")

if __name__ == "__main__":
    main()
