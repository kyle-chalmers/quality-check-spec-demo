# Wire length QC

Quality-check wire lengths in CAD spec Excel files before they reach the manufacturing line. Flags wires that exceed manufacturing rules (e.g. too long, too short) and optionally compares against an approved baseline.

## Quick start

1. **Install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # or `.venv\Scripts\activate` on Windows
   pip install -r requirements.txt
   ```

2. **Run QC on a spec**
   ```bash
   python run_qc.py specs/your_spec.xlsx
   ```
   Report is written to `specs/your_spec_qc_report.csv`.

3. **Get narrative suggestions**
   ```bash
   python suggest_review.py specs/your_spec.xlsx
   ```

**Or use Cursor**: Say "Kick off the wire length QC" or "Run the quality check on this spec" — the skill runs the above for you.

## Config

Edit `manufacturing_rules.yaml` to set:
- `length_thresholds.max_inches` — flag wires longer than this
- `length_thresholds.min_inches` — flag wires shorter than this
- `default_tolerance` — global tolerance when Excel has no per-wire value
- `approved_baseline` — path to released spec file for compare-to-approved

## Excel schema

One row per part number. Columns: `PartNumber`, `Wire_1`, `Wire_2`, ... (optionally `Wire_1_tol`, etc.). See [docs/excel_schema.md](docs/excel_schema.md).

## Approved baseline workflow

When a spec is **released** and sent to manufacturing:

1. Copy the released spec to `released_wire_lengths.xlsx` in the project root (or set `approved_baseline` in config to your path).
2. Future QC runs will compare new specs to this baseline and flag any changes.

To create your first baseline:
```bash
cp specs/current_spec.xlsx released_wire_lengths.xlsx
```

## Files

| File | Purpose |
|------|---------|
| `run_qc.py` | QC engine — runs checks, outputs report |
| `suggest_review.py` | Summarizes report with "what to check and why" |
| `manufacturing_rules.yaml` | Rules and thresholds (edit as needed) |
| `specs/` | Put your spec Excel files here |
| `.cursor/skills/wire-length-qc/` | Cursor skill — run QC via chat |
