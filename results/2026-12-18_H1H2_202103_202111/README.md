# H1・H2 を検証の例の KG に当てた結果（3月版 → 11月版）

2026/12/18。②の最初のルール H1・H2（水平・抜け）を、単体テストを通したあとで本物の KG に当てた。

## 使ったもの

- KG：`results/2026-12-18_kg_202103_202111/kg.ttl.gz`（印と満たす関係の上の層を足したもの）
- ルール：`shacl/rules/H1.ttl`・`H2.ttl`（決めた数え方）、`shacl/rules/strict/H1_strict.ttl`・`H2_strict.ttl`（見比べ用の厳しい版）
- 道具：Python 3、rdflib 7.6.0、pySHACL 0.40.2（`advanced=True`、推論なし）

## ファイル

| ファイル | 中身 |
| --- | --- |
| `unit_tests.txt` | 単体テストの結果（H1・H2 とも 6個すべて一致） |
| `main/report.csv`・`main/report.ttl` | 決めた数え方の報告（CSV と pySHACL の検査レポート） |
| `strict/report.csv`・`strict/report.ttl` | 厳しい版の報告 |

## 結果

**決めた数え方（一番下の要求だけを確かめ、上のまとめの満たす関係も数える）**：1件

| ルール | 重さ | モデル | 要求 |
| --- | --- | --- | --- |
| H1 | 違反 | R1 | `engineSpecification::drivePowerInterface` |

H2 は報告なし。3月版の `drivePowerInterface` は、自分にも上のまとめ `engineSpecification` にも満たす関係がない（3月版の `engine` が満たしているのは `torqueGeneration` だけ）。

**厳しい版（一番下の要求に直接の満たす関係があるかだけを見る）**：8件（H1 3件、H2 5件）

| ルール | 要求 |
| --- | --- |
| H1 | `drivePowerInterface`、`cityFuelEconomyRequirement`、`highwayFuelEconomyRequirement` |
| H2 | `drivePowerOutputRequirement`、`torqueGenerationRequirement`、`cityFuelEconomyRequirement`、`highwayFuelEconomyRequirement`、`vehicleMassRequirement` |

厳しい版で増えた7件は、どれも上のまとめの要求に満たす関係があるもの（3月版は `vehicleFuelEconomyRequirements`、11月版は `vehicleSpecification`・`engineSpecification`）。書き方の違い（まとめに書くか、中の要求に書くか）で出る報告で、決めた数え方では出ない。

どちらの数も、2026/12/17 に手で数えた見込み（決めた数え方で H1 1件、厳しい版で H1 3件・H2 5件）と一致した。

## 再現のしかた

```
python shacl/run_tests.py
python shacl/check_kg.py --kg results/2026-12-18_kg_202103_202111/kg.ttl.gz ^
  --rule shacl/rules/H1.ttl --rule shacl/rules/H2.ttl --out results/2026-12-18_H1H2_202103_202111/main
python shacl/check_kg.py --kg results/2026-12-18_kg_202103_202111/kg.ttl.gz ^
  --rule shacl/rules/strict/H1_strict.ttl --rule shacl/rules/strict/H2_strict.ttl --out results/2026-12-18_H1H2_202103_202111/strict
```
