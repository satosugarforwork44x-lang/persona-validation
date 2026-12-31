#!/usr/bin/env bash
# Self-test: generate personas, run them through the demo, measure pages, estimate journeys.
set -euo pipefail
cd "$(dirname "$0")"
OUT=${OUT:-/tmp/pv-selftest}; mkdir -p "$OUT"
BASE="file://$(pwd)/demo/index.html#/"
python3 ../scripts/make_personas.py spec.example.json --edge edge.example.json -o "$OUT/personas.json"
python3 ../scripts/run_personas.py "$OUT/personas.json" adapter_demo.py --base "$BASE" -o "$OUT/REPORT.md"
# control: the product is broken on purpose; every run must notice at least one fault (references/verification.md)
python3 ../scripts/run_personas.py "$OUT/personas.json" adapter_demo.py --base "$BASE" --control -o "$OUT/CONTROL.md"
python3 ../scripts/measure_pages.py --base "$BASE" --routes "" quiz help --locale ja-JP --locale en-US --selector "#view" -o "$OUT/pages.json"
python3 ../scripts/journey_sim.py "$OUT/personas.json" "$OUT/pages.json" journey.example.json -o "$OUT/JOURNEY.md"
python3 ../scripts/ui_audit.py "$OUT/personas.json" --config ui.example.json -o "$OUT/UI.md"
echo "reports in $OUT"

# markers named in expectations but never returned are reported (a never-emitted must_not would pass untested)
python3 - <<'PY'
import sys
sys.path.insert(0, "../scripts")
import run_personas as m
ps = [{"expect": {"must": ["[result]"], "must_not": ["[error]", "[leak]"]}}]
rows = [{"seen": ["[result]", "[error]"]}]
never = m.marker_coverage(ps, rows)
assert len(never) == 1 and "[leak]" in never[0] and "passed in every run" in never[0], never
assert m.marker_coverage(ps, rows, {"[result]", "[error]", "[leak]"}) == [], "declared markers that did not happen are fine"
d = m.marker_coverage(ps, rows, {"[result]", "[error]"})
assert len(d) == 1 and "MARKERS do not include it" in d[0], d
print("markers ok: expectation markers no run returned are flagged, and those the adapter cannot emit are named")
PY

python3 ../scripts/check_docs.py
