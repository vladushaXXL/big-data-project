#!/usr/bin/env python3
import os
import json
import logging
import subprocess
from datetime import datetime
from kafka import KafkaConsumer

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

KAFKA_BOOTSTRAP_SERVERS = 'localhost:9092'
TOPIC = 'raw-data'
HDFS_BASE_PATH = '/user/cloudera/raw_data'

def create_consumer():
    try:
        consumer = KafkaConsumer(
            TOPIC,
            bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
            auto_offset_reset='earliest',
            enable_auto_commit=True,
            group_id='consumer-group',
            value_deserializer=lambda v: json.loads(v.decode('utf-8')),
            key_deserializer=lambda k: k.decode('utf-8') if k else None
        )
        logger.info("Connected to Kafka")
        return consumer
    except Exception as e:
        logger.error(f"Failed to create consumer: {e}")
        return None

def save_to_hdfs(data, source, date_str, timestamp):
    hdfs_dir = f"{HDFS_BASE_PATH}/source={source}/date={date_str}"
    hdfs_file = f"{hdfs_dir}/msg_{timestamp}.json"
    
    try:
        # mkdir -p (без проверки ошибок)
        subprocess.call(f"hdfs dfs -mkdir -p {hdfs_dir}", shell=True)
        
        temp_file = f"/tmp/kafka_msg_{timestamp}.json"
        with open(temp_file, 'w') as f:
            json.dump(data, f)
        
        subprocess.call(f"hdfs dfs -put -f {temp_file} {hdfs_file}", shell=True)
        os.remove(temp_file)
        return True
    except Exception as e:
        logger.error(f"Save error: {e}")
        return False

def main():
    logger.info("Starting Consumer...")
    
    # Проверка HDFS (без capture_output)
    result = subprocess.call("hdfs dfs -ls /", shell=True)
    if result != 0:
        logger.error("HDFS not available")
        return
    logger.info("HDFS OK")
    
    consumer = create_consumer()
    if not consumer:
        return
    
    logger.info(f"Listening to '{TOPIC}'. Press Ctrl+C to stop.")
    count = 0
    
    try:
        for msg in consumer:
            value = msg.value
            source = value.get('source', 'unknown')
            timestamp = value.get('timestamp', datetime.now().isoformat())
            date_str = timestamp[:10]
            logger.info(f"Got: {value.get('date')} -> {value.get('rate')}")
            if save_to_hdfs(value, source, date_str, timestamp.replace(':', '-').replace('.', '-')):
                count += 1
                logger.info(f"Saved to HDFS: {count}")
    except KeyboardInterrupt:
        logger.info(f"Stopped. Total: {count}")
    finally:
        consumer.close()

if __name__ == "__main__":
    main()
