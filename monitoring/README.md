Monitoring notes:
- Use Evidently for generating drift reports.
- Example:
  python monitoring/drift_monitor.py --reference dataset/sample.csv --current ./out/part-00000-xxxx.parquet
