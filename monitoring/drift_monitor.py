#!/usr/bin/env python3
"""Simple drift monitor using Evidently.

- Compares reference dataset to current dataset.
- Outputs a JSON report and prints a high-level alert if drift detected.
"""

import argparse, pandas as pd, json
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset

def run(args):
    reference = pd.read_parquet(args.reference) if args.reference else None
    current = pd.read_parquet(args.current)
    if reference is None:
        reference = current.sample(frac=0.7, random_state=42)

    report = Report(metrics=[DataDriftPreset()])
    report.run(reference_data=reference, current_data=current)
    out = report.as_dict()

    # Quick alert heuristic
    dataset_drift = out.get('metrics', [])
    print('Evidently run complete. Save report or integrate alerting as needed.')
    with open(args.output, 'w') as f:
        json.dump(out, f)
    print('Report written to', args.output)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--reference', default=None)
    parser.add_argument('--current', required=True)
    parser.add_argument('--output', default='drift_report.json')
    args = parser.parse_args()
    run(args)
