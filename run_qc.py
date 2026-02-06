#!/usr/bin/env python3
"""
Wire length QC engine. Runs checks on Excel spec files and outputs a report.
Usage: python run_qc.py <spec.xlsx> [--output report.csv]
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd
import yaml


def load_config(config_path: Path = None) -> dict:
    if config_path is None:
        config_path = Path(__file__).parent / "manufacturing_rules.yaml"
    with open(config_path) as f:
        return yaml.safe_load(f)


def load_spec(spec_path: Path) -> pd.DataFrame:
    return pd.read_excel(spec_path)


def get_wire_columns(df: pd.DataFrame) -> list:
    """Find wire length columns (Wire_1, Wire_2, ...)."""
    return [c for c in df.columns if re.match(r"Wire_\d+$", str(c))]


def get_tolerance_columns(df: pd.DataFrame) -> dict:
    """Map wire column -> tolerance column if present."""
    tol_cols = [c for c in df.columns if re.match(r"Wire_\d+_tol$", str(c))]
    return {
        re.match(r"(Wire_\d+)_tol", c).group(1): c
        for c in tol_cols
    }


def run_checks(df: pd.DataFrame, config: dict, approved_df: pd.DataFrame | None = None) -> pd.DataFrame:
    part_col = "PartNumber"
    wire_cols = get_wire_columns(df)
    tol_map = get_tolerance_columns(df)
    default_tol = config.get("default_tolerance", 0.5)
    max_in = config.get("length_thresholds", {}).get("max_inches")
    min_in = config.get("length_thresholds", {}).get("min_inches")

    if part_col not in df.columns:
        raise ValueError(f"Expected column '{part_col}' not found. Columns: {list(df.columns)}")
    if not wire_cols:
        raise ValueError("No wire columns (Wire_1, Wire_2, ...) found.")

    rows = []
    approved_lookup = None
    if approved_df is not None and part_col in approved_df.columns:
        approved_lookup = approved_df.set_index(part_col).to_dict("index")

    for _, row in df.iterrows():
        part = row[part_col]
        for wire_col in wire_cols:
            val = row.get(wire_col)
            if pd.isna(val):
                continue
            try:
                length = float(val)
            except (TypeError, ValueError):
                continue

            reasons = []
            status = "PASS"

            # Tolerance check (if we have a nominal or tolerance)
            tol_col = tol_map.get(wire_col)
            tol = default_tol
            if tol_col and tol_col in df.columns:
                t = row.get(tol_col)
                if not pd.isna(t):
                    tol = float(t)
            # For tolerance we'd need nominal - skip if no baseline; or flag extreme outliers
            # Simple: just use length thresholds for now

            # Length threshold checks
            if max_in is not None and length > max_in:
                reasons.append("LONGER_THAN_RULE")
                status = "FAIL"
            if min_in is not None and length < min_in:
                reasons.append("SHORTER_THAN_RULE")
                status = "FAIL"

            # Compare to approved
            approved_len = None
            if approved_lookup and part in approved_lookup:
                app = approved_lookup[part]
                if wire_col in app and not pd.isna(app.get(wire_col)):
                    approved_len = float(app[wire_col])
                    if abs(length - approved_len) > 1e-6:
                        reasons.append("CHANGED_VS_APPROVED")
                        status = "FAIL"

            if reasons or status == "FAIL":
                rows.append({
                    "part_number": part,
                    "wire": wire_col,
                    "length": length,
                    "tolerance": tol,
                    "approved_length": approved_len,
                    "status": status,
                    "reasons": "; ".join(reasons),
                })

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Run wire length QC on a spec file.")
    parser.add_argument("spec", type=Path, help="Path to Excel spec file")
    parser.add_argument("--output", "-o", type=Path, help="Output report path (default: <spec_stem>_qc_report.csv)")
    parser.add_argument("--format", "-f", choices=["csv", "xlsx"], default="csv", help="Report format")
    parser.add_argument("--config", "-c", type=Path, default=None, help="Path to manufacturing_rules.yaml")
    args = parser.parse_args()

    if not args.spec.exists():
        print(f"Error: Spec file not found: {args.spec}", file=sys.stderr)
        sys.exit(1)

    config = load_config(args.config)
    df = load_spec(args.spec)

    approved_df = None
    baseline = config.get("approved_baseline")
    if baseline:
        baseline_path = Path(__file__).parent / baseline
        if baseline_path.exists():
            approved_df = pd.read_excel(baseline_path)

    report = run_checks(df, config, approved_df)

    out_path = args.output
    if out_path is None:
        ext = ".xlsx" if args.format == "xlsx" else ".csv"
        out_path = args.spec.parent / f"{args.spec.stem}_qc_report{ext}"

    if str(out_path).endswith(".xlsx"):
        report.to_excel(out_path, index=False)
    else:
        report.to_csv(out_path, index=False)
    print(f"Report written to {out_path}")
    if len(report) > 0:
        print(f"Flagged: {len(report)} part/wire combinations")
        print(report.to_string(index=False))
    else:
        print("No issues flagged.")


if __name__ == "__main__":
    main()
