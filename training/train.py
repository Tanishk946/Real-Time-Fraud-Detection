#!/usr/bin/env python3
"""Offline training script. Trains LightGBM, logs metrics to MLflow, and registers model.

Usage:
python3 training/train.py --data dataset/sample.csv --mlflow-uri http://localhost:5000
"""

import argparse, os
import pandas as pd
import lightgbm as lgb
import mlflow
import mlflow.lightgbm
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import precision_score, recall_score, roc_auc_score
from features.feature_engineering import fit_preprocessors, transform, save_encoders

def load_data(path):
    df = pd.read_csv(path)
    if 'isFraud' not in df.columns:
        df['isFraud'] = (df['amount'] > df['amount'].quantile(0.999)).astype(int)
    return df

def train(args):
    mlflow.set_tracking_uri(args.mlflow_uri)
    mlflow.set_experiment('fraud_detection')
    with mlflow.start_run():
        df = load_data(args.data)
        encs = fit_preprocessors(df)
        df_trans = transform(df, encs)
        X = df_trans.drop(columns=['isFraud','transaction_id','timestamp'], errors='ignore')
        y = df_trans['isFraud'].astype(int)

        X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

        params = {
            'objective':'binary',
            'metric':'binary_logloss',
            'verbosity':-1,
            'boosting_type':'gbdt',
            'learning_rate':0.05,
            'num_leaves':64,
            'n_estimators':1000
        }
        mlflow.log_params(params)

        model = lgb.LGBMClassifier(**params)
        model.fit(X_train, y_train, eval_set=[(X_val,y_val)], early_stopping_rounds=30, verbose=False)

        preds = model.predict_proba(X_val)[:,1]
        pred_labels = (preds > 0.5).astype(int)

        precision = precision_score(y_val, pred_labels, zero_division=0)
        recall = recall_score(y_val, pred_labels, zero_division=0)
        auc = roc_auc_score(y_val, preds)

        mlflow.log_metric('precision', precision)
        mlflow.log_metric('recall', recall)
        mlflow.log_metric('auc', auc)

        # log and register model
        mlflow.lightgbm.log_model(model, 'model', registered_model_name='fraud-lightgbm')

        # save encoders
        os.makedirs(args.artifact_dir, exist_ok=True)
        enc_path = os.path.join(args.artifact_dir, 'encoders.joblib')
        save_encoders(encs, enc_path)
        mlflow.log_artifact(enc_path)

        print(f'Precision: {precision:.4f}, Recall: {recall:.4f}, AUC: {auc:.4f}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', required=True)
    parser.add_argument('--mlflow-uri', default='http://localhost:5000')
    parser.add_argument('--artifact-dir', default='./artifacts')
    args = parser.parse_args()
    train(args)
