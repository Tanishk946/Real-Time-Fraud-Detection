# Dataset instructions

## IEEE-CIS Fraud Detection (Kaggle)
The official dataset is on Kaggle. You will need a Kaggle account and API token.

1. Install kaggle CLI and authenticate (put `kaggle.json` in ~/.kaggle/).
2. Run:
   ```
   kaggle competitions download -c ieee-fraud-detection -p dataset/
   unzip dataset/ieee-fraud-detection.zip -d dataset/ieee
   ```
3. For local quick demo, we include a small synthetic sample `dataset/sample.csv`.

## PaySim
We provide a lightweight generator `data_generator/paysim_generator.py` to produce streaming transactions.
