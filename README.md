# Real-Time Fraud Detection with Drift Monitoring

Repo: `Tanishk946/Fraud-Detection`

This repository is a full, ready-to-run example of a real-time fraud detection system:
- Kafka producer (data generator) to simulate transactions
- PySpark Structured Streaming consumer that enriches and writes features to parquet/S3
- Offline training pipeline using LightGBM with MLflow tracking & model registry
- FastAPI scoring service (Dockerized) that loads the model from MLflow registry
- Drift monitoring using Evidently (scriptable; outputs report & alerts)
- Kubernetes manifests for deployment and GitHub Actions for CI/CD

**Defaults used**
- Kafka: `localhost:9092`
- MLflow: `http://localhost:5000` (local docker-compose)
- S3: placeholders (e.g., `s3a://your-bucket-name/`)
- Repo name: `Tanishk946/Fraud-Detection`

## Quick local demo (recommended order)

Prereqs: Docker, docker-compose, Java (for Kafka if using local), Python 3.10+, Spark (for spark-submit testing)

1. Start local Kafka (use docker-compose in `infra/local-kafka` or your preferred setup).
2. Start MLflow tracking server (local docker-compose):
   ```bash
   cd mlflow
   docker-compose up -d
   ```
3. Start data generator to push messages into Kafka:
   ```bash
   python3 data_generator/paysim_generator.py --bootstrap-server localhost:9092 --topic transactions --rate 500
   ```
4. Start PySpark consumer (writes enriched parquet locally or to S3 placeholder):
   ```bash
   spark-submit --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1      ingestion/kafka_consumer_pyspark.py      --bootstrap-server localhost:9092 --topic transactions --checkpoint ./checkpoints --output-path ./out
   ```
5. Train model and register with MLflow:
   ```bash
   python3 training/train.py --data dataset/sample.csv --mlflow-uri http://localhost:5000
   ```
6. Build and run scoring service:
   ```bash
   docker build -t fraud-scorer:local serving/
   docker run -p 8080:8080 -e MLFLOW_TRACKING_URI=http://host.docker.internal:5000 fraud-scorer:local
   ```
7. Test predict:
   ```bash
   curl -X POST "http://localhost:8080/predict" -H "Content-Type: application/json"      -d '[{"transaction_id":"1","timestamp":"2025-01-01T00:00:00Z","amount":120.5,"oldbalanceOrg":500,"oldbalanceDest":300,"type":"PAYMENT"}]'
   ```
8. Run drift monitor:
   ```bash
   python3 monitoring/drift_monitor.py --reference dataset/reference.parquet --current ./out/recent.parquet
   ```

## Files & folders
- `dataset/` instructions + small sample
- `data_generator/` PaySim-like generator & replay script
- `ingestion/` PySpark consumer (structured streaming)
- `features/` feature engineering helpers
- `training/` offline train + MLflow logging
- `serving/` FastAPI scoring service + Dockerfile
- `monitoring/` Evidently based drift monitor
- `mlflow/` docker-compose for local MLflow server
- `k8s/` Kubernetes manifests (Deployment, Service, HPA)
- `.github/workflows/` GitHub Actions CI/CD skeleton
- `infra/` local Kafka compose + notes for cloud infra

## Replace placeholders
Search/replace:
- `your-bucket-name`
- Docker image names (DockerHub/ECR)
- MLflow URI if using remote

## Security & secrets
- Do NOT commit AWS keys or secrets.
- Use GitHub Secrets for CI/CD.
- Use IAM roles or Kubernetes service accounts in production.

---
