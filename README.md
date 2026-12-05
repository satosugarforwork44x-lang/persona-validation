# persona-validation

出典にもとづく、リアルな人物像（ペルソナ）を大量に作り、Web アプリ・アンケート・ゲーム・オンラインサービスを、実際の利用者に出す前に確かめるためのスキルです。

Build many realistic, source-grounded personas and use them to test a web app, questionnaire, game or online service before real users see it. English summary below.

## できること

| やること | 中身 |
|---|---|
| 人物像を作る | 立場と目的、性格（Big Five を連続値で）、正直さ（6種類）、オンラインでの自己呈示、世代、文化と言語、端末、我慢できる長さ、読む速さ |
| 期待を先に書く | その人に何が届くべきか、何が出てはいけないか、偏りをアプリが見抜けるか |
| 実際の製品で通す | Playwright で一人ずつ答え、期待と照合（スマートフォン幅とPC幅） |
| 行動を見積もる | 滞在時間・途中でやめる・目的に届くかを、出典付きの仮定でモンテカルロ |
| 記録する | 仮定の表を先頭に、見積もりであることを明記したレポート |

## このスキルの考え方

- 人物像は宣伝用の肖像ではなく、**テストのための人**です。
- 「実際の状況」と「答え」を分けます。一貫した嘘や自覚のなさを、アプリが見抜けるかを確かめられます。
- 数字には出典を付け、出典がないものは「仮定」と書きます。
- 実在の人（自分・家族・同僚・プレイヤー）をもとにした人物像は作りません。
- 性格はタイプ（MBTI など）ではなく、連続した軸で扱います。世代はステレオタイプではなく、文脈として扱います。

## 使い方

スキルとして使う場合は、このリポジトリのフォルダをそのまま Claude のスキルとして追加します（`SKILL.md` が入口です）。

スクリプトだけを使う場合：

```bash
pip install playwright && playwright install chromium
cd examples && ./selftest.sh        # デモで一通り動かす（レポートは /tmp/pv-selftest）
```

自分の製品で使うときの流れ：

1. `examples/presets/` から近い種類を選び、`spec.json` を書く（立場・割合・性格の偏り・言語・期待）
2. `python3 scripts/make_personas.py spec.json --edge edge.json -o personas.json`
3. 製品に合わせて `adapter.py` を書く（`examples/adapter_demo.py` が見本）
4. `python3 scripts/run_personas.py personas.json adapter.py --base URL -o REPORT.md`
5. `python3 scripts/measure_pages.py --base URL --routes "" page1 page2 --locale ja-JP --locale en-US -o pages.json`
6. `python3 scripts/journey_sim.py personas.json pages.json journey.json -o JOURNEY.md`

## 構成

| パス | 内容 |
|---|---|
| `SKILL.md` | 手順と規則 |
| `references/persona_schema.md` | 人物像の項目、手で書くべき端の人物像 |
| `references/personality.md` | Big Five、刺激を求める傾向、ダークトライアド、動機、活力 |
| `references/honesty.md` | 正直さの6種類と、アプリの設計への影響 |
| `references/online.md` | オンラインの自己呈示、世代、文化と言語、ゲーム・コミュニティの人物像 |
| `references/assumptions.md` | 行動の仮定と出典 |
| `references/pitfalls.md` | つまずきやすい点（ヘッドレスブラウザの言語、保存値の形式、乱数のずれなど） |
| `references/bibliography.md` | 文献一覧（PDF は著作権のため含めない） |
| `scripts/` | 生成・実行・計測・見積もり（Python。生成と見積もりは標準ライブラリのみ） |
| `references/domains.md` | 製品の種類ごとの出発点（アンケート・情報サイト・登録と導入・買い物・SNS・ゲーム・学習・公的な相談） |
| `examples/presets/` | 上の8種類の仕様の雛形 |
| `examples/` | 動作確認用の小さなデモ（短く作れるのでゲームのチェック画面にしただけ）、仕様、アダプタ、端の人物像、自己テスト |

## 限界

- 人物像は実際の利用者の代わりにはなりません。データにもとづく人物像のほうが、思い込みにもとづく人物像より信頼できます。
- 一貫して自分に有利に答える人、自覚のない人は、自己申告だけでは見抜けません。
- 性格から行動への換算は、出典が大きさを示していない限り「仮定」です。

## English summary

A skill (start at `SKILL.md`) and a small toolkit:

- `make_personas.py` generates deep users and visitors from a JSON spec: role, Big Five (continuous), six honesty styles, online self-presentation, generation, language and auto-translation, device, patience, reading speed and share. Each persona is seeded from its id.
- `run_personas.py` drives the real product through a small adapter and checks each persona's expectations at phone and desktop widths.
- `measure_pages.py` and `journey_sim.py` estimate time, drop-out and goal reach, with the assumptions table first.
- `references/` explains every layer with sources; numbers without a source are labelled as assumptions.

Never base a persona on an identifiable real person. Personas are test fixtures, not a substitute for real users.

## License

MIT (see `LICENSE`). Papers listed in `references/bibliography.md` are not included.
