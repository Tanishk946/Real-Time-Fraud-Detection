#!/usr/bin/env python3
"""PySpark Structured Streaming consumer template.

Reads JSON messages from Kafka topic, parses them, performs lightweight feature enrichments,
and writes to parquet files (local or s3a:// path).

Usage via spark-submit:
spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1 ingestion/kafka_consumer_pyspark.py \
  --bootstrap-server localhost:9092 --topic transactions --checkpoint ./checkpoints --output-path ./out
"""

import argparse
from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, to_timestamp, window, expr
from pyspark.sql.types import StructType, StructField, StringType, DoubleType, IntegerType, TimestampType

def get_schema():
    return StructType([
        StructField('transaction_id', StringType()),
        StructField('timestamp', StringType()),
        StructField('amount', DoubleType()),
        StructField('oldbalanceOrg', DoubleType()),
        StructField('newbalanceOrig', DoubleType()),
        StructField('oldbalanceDest', DoubleType()),
        StructField('newbalanceDest', DoubleType()),
        StructField('type', StringType()),
        StructField('isFraud', IntegerType())
    ])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bootstrap-server', default='localhost:9092')
    parser.add_argument('--topic', default='transactions')
    parser.add_argument('--checkpoint', default='./checkpoints')
    parser.add_argument('--output-path', default='./out')
    args = parser.parse_args()

    spark = SparkSession.builder.appName('fraud-ingestion').getOrCreate()
    spark.sparkContext.setLogLevel('WARN')

    raw = spark.readStream.format('kafka') \
        .option('kafka.bootstrap.servers', args.bootstrap_server) \
        .option('subscribe', args.topic) \
        .option('startingOffsets', 'latest') \
        .load()

    schema = get_schema()
    parsed = raw.select(from_json(col('value').cast('string'), schema).alias('data')).select('data.*')
    parsed = parsed.withColumn('ts', to_timestamp(col('timestamp')))

    # Simple example features: 1 min window count and sum per type
    agg = parsed.groupBy(window(col('ts'), '1 minute'), col('type')) \
        .agg(expr('count(*) as cnt'), expr('sum(amount) as sum_amount'))

    # join back to parsed stream by type and approximate window
    joined = parsed.join(agg, (parsed.type == agg.type) & (agg.window.start <= parsed.ts) & (agg.window.end >= parsed.ts), 'left') \
                   .drop('window')

    # write out as parquet for downstream training/monitoring
    query = joined.writeStream \
        .format('parquet') \
        .option('path', args.output_path) \
        .option('checkpointLocation', args.checkpoint) \
        .outputMode('append') \
        .start()

    query.awaitTermination()

if __name__ == '__main__':
    main()
