# Effects / 効果

Measured on 2027-01-01 with Python 3.13. Numbers change when the skill or the measured repositories change; rerun the commands below before quoting them.

2027-01-01 に測定。スキルや測った対象が変われば数字も変わるので、引用する前に下のコマンドで測り直してください。

## 1. People per run / 1 回で作る人数

`scripts/make_personas.py` on the bundled specs, run twice each:

| Spec | Deep users | Visitors | Total | Same result twice |
|---|---:|---:|---:|---|
| `examples/spec.example.json` | 120 | 80 | 200 | yes |
| `examples/presets/community.json` | 200 | 150 | 350 | yes |
| `examples/presets/game.json` | 200 | 150 | 350 | yes |
| `examples/presets/learning.json` | 200 | 150 | 350 | yes |
| `examples/presets/onboarding.json` | 200 | 150 | 350 | yes |
| `examples/presets/questionnaire.json` | 200 | 150 | 350 | yes |
| `examples/presets/shop.json` | 200 | 150 | 350 | yes |
| `examples/presets/content.json` | 0 | 150 | 150 | yes |
| `examples/presets/public_service.json` | 0 | 150 | 150 | yes |

Each deep persona has 14 fields: `id kind role title sources traits honesty detectable generation context online extra goal expect`.

## 2. Tokens: source vs. measurement / ソースと測定結果

`scripts/measure_pages.py` on the open-source game 2048 (gabrielecirulli/2048, opened as a local file, en-US, widths 390 and 1280):

| App | Source (.html .js .css .scss, chars) | Measurement (chars) | Ratio | Same result twice |
|---|---:|---:|---:|---|
| 2048 | 61,277 | 1,429 | 2.3% | yes |

2048 is a small app; the share of the measurement falls as the source grows, but only this app was measured here. Claude still reads `SKILL.md` and the screens it needs to confirm a finding.

## Reproduce / 再現

```bash
python3 scripts/make_personas.py examples/spec.example.json -o a.json
python3 scripts/make_personas.py examples/spec.example.json -o b.json && cmp a.json b.json
git clone --depth 1 https://github.com/gabrielecirulli/2048 /tmp/2048
python3 scripts/measure_pages.py --base "file:///tmp/2048/index.html" --routes "" --locale en-US -o pages.json && wc -c pages.json
```
