---
name: wire-length-qc
description: Runs wire length quality checks on CAD spec Excel files. Use when the user receives a new spec file, asks to kick off the wire length QC, run the quality check on a spec, or says they have a new spec to check.
---

# Wire length QC

Run the wire length quality check on a CAD spec Excel file. The agent runs the scripts and presents the report — the user does not run terminal commands.

## When to use

User says they received a new spec and want to run the QC, or asks to "kick off" / "run" the wire length quality check. Triggers: wire length QC, quality check spec, check this spec file, kick off the process.

## What to do

1. **Resolve the spec file**
   - Use the file the user @-mentioned, or the path they gave
   - Or the most recent `.xlsx` in `specs/` or project root
   - Or ask once: "Which Excel file should I run the QC on?"

2. **Run the QC engine**
   From the project root: `python run_qc.py <path_to_spec.xlsx>` (or `source .venv/bin/activate && python run_qc.py ...` if venv exists).
   If the script fails (missing deps, bad path), report the error and suggest fixes.

3. **Run the narrative step (if available)**
   If `suggest_review.py` exists: run `python suggest_review.py <path_to_spec.xlsx>` and include its output in the summary.

4. **Summarize for the user**
   Present: (a) where the report file was written, (b) how many parts/wires were flagged and for what reasons, (c) the "what to check and why" narrative if available. Offer to open or paste the report path.

5. **Do not**
   Ask the user to run terminal commands themselves; the agent runs them.
