# Infra notes

Local Kafka:
- Use `docker-compose -f infra/local-kafka/docker-compose.yml up -d` to start Zookeeper + Kafka locally.

MLflow:
- Start MLflow with `cd mlflow && docker-compose up -d`

Cloud:
- For production, provision managed Kafka (MSK/Confluent), S3, EKS, and RDS or other backend for MLflow.
- Use IAM roles and Kubernetes service accounts.

