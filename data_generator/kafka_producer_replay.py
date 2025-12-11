#!/usr/bin/env python3
"""Replay a CSV/JSON file to Kafka topic for testing."""
import argparse, json, time, pandas as pd
from confluent_kafka import Producer

def replay(file, bootstrap, topic, delay=0.001):
    p = Producer({'bootstrap.servers': bootstrap})
    if file.endswith('.csv'):
        df = pd.read_csv(file)
        for _, row in df.iterrows():
            p.produce(topic, json.dumps(row.fillna('').to_dict()).encode('utf-8'))
            p.poll(0)
            time.sleep(delay)
    else:
        with open(file) as f:
            for line in f:
                p.produce(topic, line.strip().encode('utf-8'))
                p.poll(0)
                time.sleep(delay)
    p.flush()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', required=True)
    parser.add_argument('--bootstrap', default='localhost:9092')
    parser.add_argument('--topic', default='transactions')
    parser.add_argument('--delay', type=float, default=0.001)
    args = parser.parse_args()
    replay(args.file, args.bootstrap, args.topic, args.delay)
