#!/usr/bin/env bash
# Self-test: generate personas, run them through the demo, measure pages, estimate journeys.
set -euo pipefail
cd "$(dirname "$0")"
OUT=${OUT:-/tmp/pv-selftest}; mkdir -p "$OUT"
BASE="file://$(pwd)/demo/index.html#/"
python3 ../scripts/make_personas.py spec.example.json --edge edge.example.json -o "$OUT/personas.json"
python3 ../scripts/run_personas.py "$OUT/personas.json" adapter_demo.py --base "$BASE" -o "$OUT/REPORT.md"
python3 ../scripts/measure_pages.py --base "$BASE" --routes "" quiz help --locale ja-JP --locale en-US --selector "#view" -o "$OUT/pages.json"
python3 ../scripts/journey_sim.py "$OUT/personas.json" "$OUT/pages.json" journey.example.json -o "$OUT/JOURNEY.md"
python3 ../scripts/ui_audit.py "$OUT/personas.json" --config ui.example.json -o "$OUT/UI.md"
echo "reports in $OUT"
