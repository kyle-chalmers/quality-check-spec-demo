# Excel spec schema

Wire length specs use one row per part number with multiple columns for wire lengths.

## Column naming

| Column type | Name pattern | Example | Required |
|-------------|--------------|---------|----------|
| Part number | `PartNumber` or configurable | `PartNumber` | Yes |
| Wire lengths | `Wire_1`, `Wire_2`, ... or configurable pattern | `Wire_1`, `Wire_2` | Yes |
| Tolerances (optional) | `Wire_1_tol`, `Wire_2_tol`, ... or global | — | No |

## Default configuration

- **Part column**: `PartNumber`
- **Wire columns**: Match `Wire_\d+` or `Wire_1`, `Wire_2`, etc.
- **Tolerance**: Global ± value from config if not per-column in Excel

## Example layout

| PartNumber | Wire_1 | Wire_2 | Wire_3 | Wire_1_tol | Wire_2_tol | Wire_3_tol |
|------------|--------|--------|--------|------------|------------|------------|
| PN-001 | 12.5 | 24.0 | 8.0 | 0.5 | 1.0 | 0.25 |
| PN-002 | 18.0 | 36.0 | 10.0 | 0.5 | 1.0 | 0.25 |

Tolerance columns are optional; if absent, use `manufacturing_rules.yaml` global tolerance.
