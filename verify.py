import json
from copy import deepcopy
from pathlib import Path
from main import evaluate
sample=json.loads(Path("样例数据.json").read_text(encoding="utf-8"))
results=evaluate(sample)
first=results["incidents"]["INC-1"]
assert [row["id"] for row in first["evidence"]]==["H1","G2"]
assert first["evidence"][0]["utc"]=="2026-11-30T00:01:00+00:00"
assert first["evidence"][0]["time"]=="2026-11-30T00:01:20+00:00"
assert first["correlation"]=="multiple_sources"
assert results["incidents"]["INC-2"]["correlation"]=="single_source"
assert results["needs_clock_review"][0]["id"]=="X1"
print("PASS: clock correction reorders evidence; unknown clock retained for review")
