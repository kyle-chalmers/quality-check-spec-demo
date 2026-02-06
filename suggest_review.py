#!/usr/bin/env python3
"""
Suggest what to focus on when reviewing wire length QC results.
Reads the QC report and manufacturing rules to produce narrative guidance.
Usage: python suggest_review.py <spec.xlsx>
"""
import argparse
import sys
from pathlib import Path

import yaml


def load_config(config_path: Path = None) -> dict:
    if config_path is None:
        config_path = Path(__file__).parent / "manufacturing_rules.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Suggest what to check and why from QC results.")
    parser.add_argument("spec", type=Path, help="Path to Excel spec file (used to find the QC report)")
    args = parser.parse_args()

    report_path = args.spec.parent / f"{args.spec.stem}_qc_report.csv"
    if not report_path.exists():
        print(f"No QC report found at {report_path}. Run 'python run_qc.py {args.spec}' first.", file=sys.stderr)
        sys.exit(1)

    config = load_config()
    rules = config.get("length_thresholds", {})
    max_in = rules.get("max_inches")
    min_in = rules.get("min_inches")

    import csv
    with open(report_path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        print("No flagged items. Nothing to focus on.")
        return

    print("## What to check and why\n")
    print(f"**{len(rows)} part/wire combination(s) flagged.** Review these before release.\n")

    by_reason = {}
    for r in rows:
        for reason in (r.get("reasons", "") or "").split(";"):
            reason = reason.strip()
            if reason:
                by_reason.setdefault(reason, []).append(r)

    if "LONGER_THAN_RULE" in by_reason:
        items = by_reason["LONGER_THAN_RULE"]
        print(f"### Wires over {max_in} in (manufacturing often changes these)")
        for r in items:
            print(f"  - **{r.get('part_number', '?')}**, {r.get('wire', '?')}: {r.get('length', '?')} in")
        print()

    if "SHORTER_THAN_RULE" in by_reason:
        items = by_reason["SHORTER_THAN_RULE"]
        print(f"### Wires under {min_in} in (unusual lengths)")
        for r in items:
            print(f"  - **{r.get('part_number', '?')}**, {r.get('wire', '?')}: {r.get('length', '?')} in")
        print()

    if "CHANGED_VS_APPROVED" in by_reason:
        items = by_reason["CHANGED_VS_APPROVED"]
        print("### Changed vs approved baseline (verify intentional)")
        for r in items:
            print(f"  - **{r.get('part_number', '?')}**, {r.get('wire', '?')}: {r.get('length', '?')} in (was {r.get('approved_length', '?')})")
        print()

    print(f"Full report: {report_path}")


if __name__ == "__main__":
    main()
