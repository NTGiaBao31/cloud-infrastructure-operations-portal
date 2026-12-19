import json
from pathlib import Path

payload = json.loads(Path("application/docs/week13/scans/coverage.json").read_text(encoding="utf-8"))
totals = payload["totals"]
print(
    "TOTAL",
    totals["percent_covered_display"],
    totals["covered_lines"],
    totals["num_statements"],
)
rows = []
for name, info in payload["files"].items():
    summary = info["summary"]
    if summary["num_statements"] < 30:
        continue
    rows.append((summary["percent_covered"], name, summary["missing_lines"], summary["num_statements"]))
for percent, name, missing, statements in sorted(rows)[:12]:
    print(f"{percent:.1f} {missing}/{statements} {name}")
