#!/usr/bin/env python3
"""PaySim-like Kafka producer to simulate transactions for streaming load tests.

Usage:
python3 data_generator/paysim_generator.py --bootstrap-server localhost:9092 --topic transactions --rate 1000
"""

import json, time, argparse, random
from confluent_kafka import Producer
from uuid import uuid4
from datetime import datetime

def make_transaction():
    tx = {
        "transaction_id": str(uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "amount": round(random.expovariate(1/100), 2),
        "oldbalanceOrg": round(random.uniform(0, 2000), 2),
        "newbalanceOrig": 0.0,
        "oldbalanceDest": round(random.uniform(0, 5000), 2),
        "newbalanceDest": 0.0,
        "type": random.choice(["PAYMENT", "TRANSFER", "CASH_OUT", "DEBIT", "CASH_IN"]),
        "isFraud": 1 if random.random() < 0.002 else 0
    }
    return tx

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bootstrap-server', default='localhost:9092')
    parser.add_argument('--topic', default='transactions')
    parser.add_argument('--rate', type=int, default=1000)
    args = parser.parse_args()

    p = Producer({'bootstrap.servers': args.bootstrap_server})
    interval = 1.0 / args.rate
    print(f'Producing to {args.topic} at ~{args.rate} msg/s')

    try:
        while True:
            tx = make_transaction()
            p.produce(args.topic, json.dumps(tx).encode('utf-8'))
            p.poll(0)
            time.sleep(interval)
    except KeyboardInterrupt:
        print('Stopped')
    finally:
        p.flush()

if __name__ == '__main__':
    main()
