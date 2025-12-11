FROM python:3.10-slim
WORKDIR /app
COPY ../requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY serving /app/serving
EXPOSE 8080
ENV MLFLOW_TRACKING_URI=http://host.docker.internal:5000
ENV MODEL_NAME=fraud-lightgbm
ENV MODEL_STAGE=Production
CMD ["uvicorn", "scoring_service:app", "--host", "0.0.0.0", "--port", "8080", "--workers", "1"]
