#!/usr/bin/env python3
"""FastAPI scoring service that loads model from MLflow model registry (or local fallback)."""

import os, mlflow, joblib, pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

MLFLOW_URI = os.environ.get('MLFLOW_TRACKING_URI', 'http://localhost:5000')
MODEL_NAME = os.environ.get('MODEL_NAME', 'fraud-lightgbm')
MODEL_STAGE = os.environ.get('MODEL_STAGE', 'Production')

mlflow.set_tracking_uri(MLFLOW_URI)

app = FastAPI(title='Fraud Scoring Service')

class Transaction(BaseModel):
    transaction_id: str
    timestamp: str
    amount: float
    oldbalanceOrg: float = 0.0
    newbalanceOrig: float = 0.0
    oldbalanceDest: float = 0.0
    newbalanceDest: float = 0.0
    type: str

def load_model():
    try:
        model_uri = f'models:/{MODEL_NAME}/{MODEL_STAGE}'
        pyfunc = mlflow.pyfunc.load_model(model_uri)
        print('Loaded model from registry:', model_uri)
        return pyfunc
    except Exception as e:
        print('Could not load model from registry:', e)
        local = os.environ.get('LOCAL_MODEL_PATH')
        if local and os.path.exists(local):
            print('Loading local model at', local)
            return joblib.load(local)
        raise

model = load_model()

@app.post('/predict')
async def predict(transactions: List[Transaction]):
    df = pd.DataFrame([t.dict() for t in transactions])
    # minimal transform here; production should reuse feature pipeline
    if hasattr(model, 'predict'):
        preds = model.predict(df)
    else:
        preds = model.predict(df)
    if hasattr(preds, 'shape') and getattr(preds, 'ndim', 1) == 2:
        probs = preds[:,1].tolist()
    else:
        probs = preds.tolist()
    labels = [1 if p >= 0.5 else 0 for p in probs]
    return {'predictions': [{'transaction_id': t.transaction_id, 'probability': p, 'label': l}
                            for t,p,l in zip(transactions, probs, labels)]}
