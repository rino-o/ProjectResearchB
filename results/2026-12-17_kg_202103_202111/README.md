# 4モデルと矢印をまとめた KG（3月版 → 11月版）

2026/12/17。⓪（SysML v2 のモデルを KG にする）の終わりの形。3月版（R1・A1）と11月版（R2・A2）と、その間の垂直の関係を1つの KG にまとめた。

- `kg.ttl.gz`：KG 本体（Turtle を gzip で縮めたもの。1.7MB、広げると約15MB）
- 4モデルの区別：KG の中に「どのモデルか」の印はまだ付けていない。要素の `qualifiedName`（3月版は `VehicleModel::...`、11月版は `sfriedenthal_VehicleModel_1_simplified::...`、要求は `...::Requirements::...`、部品は `...::PartsTree::...`）で見分けられる

## 作り方

```
python sysml2kg/fetch_sysml.py --input results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json --out output/vehicle20210322.jsonld
python sysml2kg/fetch_sysml.py --input results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json --out output/vehicle202111.jsonld
python sysml2kg/build_kg.py ^
  --jsonld output/vehicle20210322.jsonld --jsonld output/vehicle202111.jsonld ^
  --ttl results/2026-12-17_unchanged_202103_202111/unchanged.ttl ^
  --ttl results/2026-12-17_vertical_202103_202111/vertical.ttl ^
  --out results/2026-12-17_kg_202103_202111/kg.ttl.gz
```

## 数（2026/12/17）

| 項目 | 数 |
| --- | --- |
| トリプル（合計） | 220964 |
| 3月版から | 60739 |
| 11月版から | 160199 |
| 同じ関係（`prb:unchanged`） | 24本（部品18、要求6） |
| 詳細化関係（`prb:refines`） | 2本（要求） |
| 導出関係（`prb:derives`） | 0本 |
| 矢印の端が KG の中に見つからないもの | 0 |
| PartUsage / RequirementUsage / SatisfyRequirementUsage | 147 / 22 / 6（範囲の外の部品・要求も含む） |

## 読み方

```python
import gzip, rdflib
g = rdflib.Graph()
g.parse(data=gzip.open("results/2026-12-17_kg_202103_202111/kg.ttl.gz").read().decode(), format="turtle")
```
