# shacl：条件を SHACL のルールで書き、KG を検査する（②）

| 場所 | 中身 |
| --- | --- |
| `rules/` | ルール（1ファイル = 1つの条件。番号は条件と同じ）。今は `H1.ttl`・`H2.ttl`・`X1.ttl`・`V1.ttl`〜`V4.ttl`（V3 は一番下の要求とまとめの要求の2つのルール） |
| `rules/strict/` | 見比べるためだけに使う厳しい版（H1・H2 で、直接の満たす関係だけを数える） |
| `tests/<ルール名>/` | 単体テスト。小さな KG（`*.ttl`、1ファイル = 1つの例）と、期待する結果 `expected.csv` |
| `run_tests.py` | 単体テストを動かし、期待する結果と自動で比べる |
| `check_kg.py` | 本物の KG にルールを当て、報告を CSV と検査レポートに書き出す |
| `mutation_check.py` | ルールをわざと書き間違えた版を単体テストに当て、テストが書き間違いに気づけるかを確かめる |
| `practice/` | 練習用 |

## 単体テストの決まり（2026/12/18）

- ルールを書く前に、例・中身・期待する結果・根拠の表を決めてから、小さな KG と `expected.csv` を作る
- 小さな KG は、上の層の矢印（`prb:satisfies`）・印（`prb:inModel`）・公式の型・`sysml:owningType`・垂直の関係の矢印だけで書く。本物の KG と同じ言葉なので、テストを通ったルールをそのまま本物に当てられる
- 例の数は MC/DC で決める（2026/12/18）：ルールの条件1つごとに、基準の例からその条件だけを変えると結果が変わる例を用意する。条件が n 個なら n+1 通り。ルールは要素ごとに判定するので、独立した例は1つの小さな KG にまとめてよい
- 例は結果（報告なし／違反／警告）で分け、その中をルールの中で通る道で分ける
- 報告に部品も付くルール（X1：要求と、ずれている部品の組）は、`expected.csv` に `value` の列を足す
- 小さな KG の要素は、できるだけ具体的な名前（「トルクを出す」→ `torque_mar`、エンジン → `engine_nov` など）で書く

## 使い方

```
python shacl/run_tests.py          すべてのルールの単体テスト
python shacl/run_tests.py H2       H2 だけ
python shacl/check_kg.py --kg results/2026-12-18_kg_202103_202111/kg.ttl.gz --rule shacl/rules/H1.ttl --rule shacl/rules/H2.ttl --out output/H1H2
```
