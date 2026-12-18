# X1 を検証の例の KG に当てた結果（3月版 → 11月版）

2026/12/18。X1（交差・ずれ。四角形が閉じるか）を、単体テストを通したあとで本物の KG に当てた。数え方は 2026/12/18 に決めたもの（H1・H2 の数え方を X1 に広げる。`shacl/rules/X1.ttl` の先頭に書いた）。

## 使ったもの

- KG：`results/2026-12-18_kg_202103_202111/kg.ttl.gz`
- ルール：`shacl/rules/X1.ttl`
- 道具：Python 3、rdflib 7.6.0、pySHACL 0.40.2（`advanced=True`、推論なし）

## ファイル

| ファイル | 中身 |
| --- | --- |
| `unit_tests.txt` | 単体テストの結果（すべて一致。X1 は 8ファイル・18通り） |
| `report.csv`・`report.ttl` | X1 の報告（0件） |

## 結果

**報告0件**（見込みどおり）。R2 の一番下の要求5個について、X1 が見た中身は次のとおり（スクリプトで数えたもの）。

| R2 の要求 | 満たす A2 の部品 | つながる R1 の要求 | それを満たす A1 の部品 | 結果 |
| --- | --- | --- | --- | --- |
| `vehicleMassRequirement` | `vehicle_b` | `vehicleMassRequirement` | `vehicle_b` | 閉じる |
| `cityFuelEconomyRequirement` | `vehicle_b` | `cityFuelEconomyRequirement` | `vehicle_b`（まとめ経由） | 閉じる |
| `highwayFuelEconomyRequirement` | `vehicle_b` | `highwayFuelEconomyRequirement` | `vehicle_b`（まとめ経由） | 閉じる |
| `torqueGenerationRequirement` | `engine` | `torqueGeneration` | `engine` | 閉じる |
| `drivePowerOutputRequirement` | `engine` | `drivePowerInterface` | なし | X1 では見ない（H1 が `drivePowerInterface` を報告済み） |

11月版の満たす部品はどれも、まとめの要求（`vehicleSpecification`・`engineSpecification`）を通して数えたもの。

## 単体テストの数（2026/12/18 に MC/DC で見直し）

最初は6ファイル（9通り）で作ったが、例の数を MC/DC（条件1つごとに、その条件だけを変えると結果が変わる例を用意する。条件が n 個なら n+1 通り）で決めることにし、
足りなかった条件の例を2ファイルにまとめて足した（`t7_mismatch_other_paths`：違反になる5組、`t8_not_looked_at`：報告なしの6組）。合わせて 18通り。
足した例で確かめている条件：要求の矢印が詳細化関係、3月版の側がまとめ経由、部品の矢印が同じ関係、対応先の部品が3月版のものか、対応先の要求が3月版のものか（ここまで違反）、
11月版の要求か、一番下の要求か、満たす部品が11月版のものか、つながる先が3月版の要求か、3月版の要求を満たす部品が3月版のものか、部品のつながる先が3月版か（ここまで報告なし）。
本物の KG の結果は変わらず0件。

## 単体テストが効いているかの確認

ルールをわざと書き間違えた版を作って単体テストに当て、どれも不一致になる（書き間違いに気づける）ことを確かめた。MC/DC で見直したあとは `shacl/mutation_check.py` で16通りを自動で試し、見逃し0（`results/2026-12-18_V_202103_202111/mutation_check.txt`）。下は最初に手で試したもの。

| わざと入れた書き間違い | 不一致になった例 |
| --- | --- |
| 「R1 とつながり、それを満たす A1 の部品がある」の除外を外す | 他のルールが報告するもの（(b)・(c) が誤って報告された） |
| 「満たす部品が A1 の何かとつながる」の除外を外す | 他のルールが報告するもの（(d) が誤って報告された） |
| 導出関係を数えない | 導出された要求で、対応がずれている（見逃した） |
| 11月版の側でまとめを数えない | 2つの部品のうち1つだけずれている（見逃した） |
| 3月版の側でまとめを数えない | まとめの要求を通して対応している（誤って報告された） |

## 再現のしかた

```
python shacl/run_tests.py
python shacl/check_kg.py --kg results/2026-12-18_kg_202103_202111/kg.ttl.gz --rule shacl/rules/X1.ttl --out results/2026-12-18_X1_202103_202111
```
