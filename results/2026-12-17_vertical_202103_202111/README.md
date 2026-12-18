# 人が決めた垂直の関係（3月版 → 11月版）

2026/12/17。`docs/2026-12-17_詳細化関係・導出関係の候補.md` で決めた矢印を、`sysml2kg/add_vertical.py` で TTL にした。

- 書き方は TTL（2026/12/17 に決定。`.sysml` に `#ModelingMetadata::Refinement` で書くのはやめた。取り込みと取り出しのやり直しが要り、要素の ID も変わるため。`.sysml` の書き方を SHACL で読む対応は今後の展望）
- 矢印の名前：詳細化関係は `prb:refines`、導出関係は `prb:derives`。向きは「具体 → 抽象」（`prb:unchanged` と同じ）

| ファイル | 中身 |
| --- | --- |
| `decisions.csv` | 決めた矢印（関係・具体の要素・抽象の要素・理由） |
| `vertical.ttl` | 上の CSV から作った矢印。`prb:refines` 2本 |

| 具体（11月版） | 関係 | 抽象（3月版） |
| --- | --- | --- |
| `engineSpecification::torqueGenerationRequirement` | 詳細化関係 | `engineSpecification::torqueGeneration` |
| `engineSpecification::drivePowerOutputRequirement` | 詳細化関係 | `engineSpecification::drivePowerInterface` |

11月版で増えた部品13個には矢印を書かない（警告として出し、候補は LLM で出す。決定事項のとおり）。

コマンド：

```
python sysml2kg/add_vertical.py ^
  --abstract results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json ^
  --concrete results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json ^
  --decisions results/2026-12-17_vertical_202103_202111/decisions.csv ^
  --out-ttl results/2026-12-17_vertical_202103_202111/vertical.ttl
```
