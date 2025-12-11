"""Offline/online feature engineering helpers used by train script and production preprocessing."""
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import joblib

CATEGORICAL = ['type']
NUMERICAL = ['amount', 'oldbalanceOrg', 'oldbalanceDest']

def fit_preprocessors(df):
    encoders = {}
    for c in CATEGORICAL:
        le = LabelEncoder()
        le.fit(df[c].astype(str).fillna('NA'))
        encoders[c] = le
    return encoders

def transform(df, encoders=None):
    df = df.copy()
    df[NUMERICAL] = df[NUMERICAL].fillna(0)
    if encoders:
        for c, le in encoders.items():
            df[c] = le.transform(df[c].astype(str).fillna('NA'))
    else:
        for c in CATEGORICAL:
            df[c] = pd.Categorical(df[c].astype(str).fillna('NA')).codes
    df['amount_ratio'] = df['amount'] / (df['oldbalanceOrg'] + 1e-6)
    return df

def save_encoders(encoders, path):
    joblib.dump(encoders, path)

def load_encoders(path):
    return joblib.load(path)
