# persona-validation

**日本語** · [English](README.en.md) · [Deutsch](README.de.md)

出典にもとづく、リアルな人物像（ペルソナ）を大量に作り、Web アプリ・アンケート・ゲーム・オンラインサービスを、実際の利用者に出す前に確かめるためのスキルです。

姉妹スキル：[persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder)（調査から設計用の人物像を作る）、[persona-tech](https://github.com/satosugarforwork44x-lang/persona-tech)（技術系の道具）、[persona-biz](https://github.com/satosugarforwork44x-lang/persona-biz)（事業の案件）。

## 効果

- **多面的な視点**：1 回で 150〜350 人の人物像を作る（付属の設定例）。一人ひとりに性格・正直さ・世代・端末・ネット上での見せ方など 14 項目があり、作り手ひとりでは想像しにくい人まで入る
- **トークンの削減**：画面はスクリプトで測り、その結果だけを読む。有名な公開 Web アプリ（2048）では、ソース 61,277 字に対し測定結果は 1,429 字（約 2.3%）
- **同じ結果**：人物像は id ごとに乱数の種が決まっているので、同じ設定なら毎回同じ人が作られる（付属の設定 9 つで 2 回ずつ確認）。画面の測定も 2 回で一致

測り方と数字の詳細：[docs/EFFECTS.md](docs/EFFECTS.md)（2027-01-01 測定）

## できること

| やること | 中身 |
|---|---|
| 製品の型を先に決める | 誰のための製品か、誰のためではないか（使わない人の人物像を当てはめない）、未成年・管理端末・人に知られたくない利用・利用者どうしのやり取りの有無、端末の割合 |
| 人物像を作る | 立場と目的、性格（Big Five を連続値で）、正直さ（6種類）、オンラインでの自己呈示、世代、文化と言語、端末、我慢できる長さ、読む速さ |
| 期待を先に書く | その人に何が届くべきか、何が出てはいけないか、偏りをアプリが見抜けるか |
| 実際の製品で通す | Playwright で一人ずつ答え、期待と照合（スマートフォン幅とPC幅） |
| 行動を見積もる | 滞在時間・途中でやめる・目的に届くかを、出典付きの仮定でモンテカルロ |
| 悪用を確かめる | 人に対して悪用する人（監視するパートナー、結果を武器にする人、嫌がらせ、なりすまし など）とその標的、製品自身のダークパターン |
| 画面を確かめる（UI） | 端末（320px の小さいスマホから、タブレット、ノートPC、デスクトップまで。縦と横）、文字の倍率、ダークモード、強制配色、アプリ内ブラウザ、回線、管理された端末、色覚・片手操作・老眼・動きを減らす設定・ストレスを人物像に持たせ、画面やデザインのモックを WCAG 2.2 の基準で確認（コントラスト、押す場所の大きさ、文字の大きさ、はみ出し、最初の画面に目的の言葉があるか、強制配色で消える部品、キーボードのフォーカス、外部への通信、読み込み時間）を端末の種類ごとに |
| 記録する | 仮定の表を先頭に、見積もりであることを明記したレポート |

## このスキルの考え方

- 人物像は宣伝用の肖像ではなく、**テストのための人**です。
- 「実際の状況」と「答え」を分けます。一貫した嘘や自覚のなさを、アプリが見抜けるかを確かめられます。
- 数字には出典を付け、出典がないものは「仮定」と書きます。
- 実在の人（自分・家族・同僚・プレイヤー）をもとにした人物像は作りません。
- 性格はタイプ（MBTI など）ではなく、連続した軸で扱います。世代はステレオタイプではなく、文脈として扱います。

## 使い方

調査データから役割を作るときは、先に [persona-builder](https://github.com/satosugarforwork44x-lang/persona-builder) で設計用の人物像を作り、`export_spec.py --target validation` で spec に書き出せます。目的ごとの確認マーカーは、アダプタが今いる画面から読み取れる形にしておきます（`references/persona_schema.md` の「Adapter markers」）。

スキルとして使う場合は、このリポジトリのフォルダをそのまま Claude のスキルとして追加します（`SKILL.md` が入口です）。

スクリプトだけを使う場合：

```bash
pip install playwright && playwright install chromium
python3 scripts/check_docs.py      # README・SKILL と実物（パス・件数）の一致を確認
cd examples && ./selftest.sh        # デモで一通り動かす（レポートは /tmp/pv-selftest）
```

自分の製品で使うときの流れ：

1. `examples/presets/` から近い種類を選び、`spec.json` を書く（立場・割合・性格の偏り・言語・期待）
2. `python3 scripts/make_personas.py spec.json --edge edge.json -o personas.json`
3. 製品に合わせて `adapter.py` を書く（`examples/adapter_demo.py` が見本）
4. `python3 scripts/run_personas.py personas.json adapter.py --base URL -o REPORT.md`（`--control` を付けてもう一度回すと、製品をわざと壊し、期待が誤りに気づけるかを確かめられる）
5. `python3 scripts/measure_pages.py --base URL --routes "" page1 page2 --locale ja-JP --locale en-US -o pages.json`
6. `python3 scripts/journey_sim.py personas.json pages.json journey.json -o JOURNEY.md`
7. `python3 scripts/ui_audit.py personas.json --config ui.json -o UI.md`（既存の人物像ファイルにも使える）

## 構成

| パス | 内容 |
|---|---|
| `docs/EFFECTS.md` | 効果の測り方と結果 |
| `SKILL.md` | 手順と規則 |
| `references/persona_schema.md` | 人物像の項目、手で書くべき端の人物像 |
| `references/personality.md` | Big Five、刺激を求める傾向、ダークトライアド、動機、活力 |
| `references/honesty.md` | 正直さの6種類と、アプリの設計への影響 |
| `references/online.md` | オンラインの自己呈示、世代、文化と言語、ゲーム・コミュニティの人物像 |
| `references/profile.md` | 最初に決める製品の型（Step 0） |
| `references/devices.md` | 端末・向き・入力・OSの設定・ブラウザ（アプリ内を含む）・回線・管理された端末（ITガバナンス） |
| `references/misuse.md` | 悪用する人の人物像と、製品自身のダークパターン |
| `references/ui.md` | UI の層：見る・触る・注意・読む・信頼。基準と出典 |
| `references/assumptions.md` | 行動の仮定と出典 |
| `references/verification.md` | 検証そのものの確かめ方（先に予想を書く、わざと壊す、手で確かめ直す、代わりに決めたことを出す） |
| `references/pitfalls.md` | つまずきやすい点（ヘッドレスブラウザの言語、保存値の形式、乱数のずれなど） |
| `references/bibliography.md` | 文献一覧（PDF は著作権のため含めない） |
| `scripts/` | 生成・実行・計測・見積もり（Python。生成と見積もりは標準ライブラリのみ） |
| `references/domains.md` | 製品の種類ごとの出発点（アンケート・情報サイト・登録と導入・買い物・SNS・ゲーム・学習・公的な相談） |
| `examples/presets/` | 上の8種類の仕様の雛形 |
| `examples/` | 動作確認用の小さなデモ（短く作れるのでゲームのチェック画面にしただけ）、仕様、アダプタ、端の人物像、自己テスト |

## Claude にスキルとして登録する

```bash
python3 scripts/build_skill.py          # SKILL.md を点検し dist/persona-validation.skill を作る
python3 scripts/build_skill.py --check  # 点検だけ
```

- **Claude（アプリ）**：`dist/persona-validation.skill` をスキルとして追加します（組織でアップロードが許可されている場合）。同じ名前のスキルは丸ごと置き換わります。
- **Claude Code**：zip を展開し、`persona-validation/` フォルダを `~/.claude/skills/`（自分用）またはプロジェクトの `.claude/skills/` に置きます。
- 点検する項目：`name` は英小文字・数字・ハイフンで 64 字以内、`description` は 1,024 字以内で山かっこを含まない。`.git`・`dist`・キャッシュは同梱しません。

## 限界

- 人物像は実際の利用者の代わりにはなりません。データにもとづく人物像のほうが、思い込みにもとづく人物像より信頼できます。
- 一貫して自分に有利に答える人、自覚のない人は、自己申告だけでは見抜けません。
- 性格から行動への換算は、出典が大きさを示していない限り「仮定」です。

## ライセンス

MIT（`LICENSE` を参照）。`references/bibliography.md` に挙げた論文は含みません。
