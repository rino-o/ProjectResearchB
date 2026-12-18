# 4モデルの KG に、印と満たす関係の上の層を足したもの（3月版 → 11月版）

2026/12/18。②（条件を SHACL のルールで書き、KG を検査する）の準備。`results/2026-12-17_kg_202103_202111/` の KG に、次の2つを足して作り直した。ルールはこの KG を読む。

- 所属の印 `prb:inModel`（値は `prb:R1`・`prb:A1`・`prb:R2`・`prb:A2`）
- 満たす関係の上の層 `prb:satisfies`（部品 → 要求）と、どの satisfy から作ったかを指す `prb:source`

元のデータ（下の層）は消していない。

## ファイル

| ファイル | 中身 |
| --- | --- |
| `in_model.ttl` | 印の矢印（65本） |
| `in_model.csv` | 印を付けた要素の一覧（モデル名・種類・qualifiedName・ID） |
| `satisfies.ttl` | 上の層の満たす関係（5本）と、元の satisfy を指す `prb:source` |
| `satisfies.csv` | KG の中の satisfy すべて（6個）と、上の層に入れたか・どう読んだか |
| `kg.ttl.gz` | KG 本体（Turtle を gzip で縮めたもの） |

## 作り方

使った道具：Python 3、rdflib 7.6.0（このとき入れた版）。入力は SysON から取り出した JSON（`results/2026-12-16_vehicle20210322_syson/`、`results/2026-12-17_vehicle202111_syson/`）。

```
set J3=results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json
set J11=results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json
set P3=VehicleModel::VehicleConfigurations::VehicleConfiguration_b
set P11=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b
set R=results/2026-12-18_kg_202103_202111

python sysml2kg/mark_models.py --input %J3% --input %J11% ^
  --part-entry "A1=%P3%::PartsTree::vehicle_b"  --req-entry "R1=%P3%::Requirements" ^
  --part-entry "A2=%P11%::PartsTree::vehicle_b" --req-entry "R2=%P11%::Requirements" ^
  --out-ttl %R%/in_model.ttl --out-csv %R%/in_model.csv

python sysml2kg/add_satisfies.py --input %J3% --input %J11% ^
  --part-entry "%P3%::PartsTree::vehicle_b" --part-entry "%P11%::PartsTree::vehicle_b" ^
  --out-ttl %R%/satisfies.ttl --out-csv %R%/satisfies.csv

python sysml2kg/fetch_sysml.py --input %J3% --out output/vehicle20210322.jsonld
python sysml2kg/fetch_sysml.py --input %J11% --out output/vehicle202111.jsonld
python sysml2kg/build_kg.py ^
  --jsonld output/vehicle20210322.jsonld --jsonld output/vehicle202111.jsonld ^
  --ttl results/2026-12-17_unchanged_202103_202111/unchanged.ttl ^
  --ttl results/2026-12-17_vertical_202103_202111/vertical.ttl ^
  --ttl %R%/in_model.ttl --ttl %R%/satisfies.ttl ^
  --out %R%/kg.ttl.gz
```

## 数（2026/12/18）

| 項目 | 数 |
| --- | --- |
| トリプル（合計） | 221059（12/17 の KG より 95 多い：印 65、上の層 30） |
| 印 `prb:inModel` | R1 8、A1 18、R2 8、A2 31（要求の使用・部品の使用。型のない要素 0） |
| 上の層 `prb:satisfies` | 5本（3月版3、11月版2。端が見つからないもの 0） |
| `prb:source` | 5本（元の satisfy が見つからないもの 0） |
| 同じ関係・詳細化関係・導出関係 | 24・2・0本（12/17 と同じ） |

## 上の層の満たす関係（5本）

| 版 | 部品（印） | 要求（印） | 読み方 |
| --- | --- | --- | --- |
| 3月版 | `vehicle_b`（A1） | `vehicleMassRequirement`（R1） | 要求の入れ物の中で上書きした `vehicle_b` を指しているので、上書きの元（部品ツリーの `vehicle_b`）へ1歩たどった |
| 3月版 | `vehicle_b`（A1） | `vehicleFuelEconomyRequirements`（R1） | 同上 |
| 3月版 | `engine`（A1） | `torqueGeneration`（R1） | 鎖 `vehicle_b.engine` のたどり着く先（`featureTarget`）。JSON の並びの最後と一致 |
| 11月版 | `engine`（A2） | `engineSpecification`（R2） | 鎖 `vehicle_b.engine` のたどり着く先 |
| 11月版 | `vehicle_b`（A2） | `vehicleSpecification`（R2） | そのまま |

上の層に入れなかったもの：11月版の Views の `satisfy requirement sv`（満たす先が要求の使用ではなく、satisfy そのものを指している）。

## 印を付けなかったもの

- 入口の下にあっても種類が違うもの：3月版の要求の入れ物 `vehicle_b_SpecificationContext` と、その中で上書きした `vehicle_b`（どちらも部品の使用で、要求の入口の下にある）
- 11月版の satisfy の中に書いた要求（`torqueGenerationRequirement :>> ...` など。部品ツリーの下にあり、要求の入口の下にない）
- 範囲の外の部品（`vehicle_a`、論理の部品ツリーなど）

## 書き方の注意

`prb:source` は、上の層の矢印そのものに付けるため、RDF の「文についての文」（reification）の形で書いた。ルールは `<部品> prb:satisfies <要求>` だけを読めばよく、元の satisfy に戻りたいときだけ次をたどる。

```
[] a rdf:Statement ; rdf:subject <部品> ; rdf:predicate prb:satisfies ; rdf:object <要求> ; prb:source <satisfy> .
```

## 読み方

```python
import gzip, rdflib
g = rdflib.Graph()
g.parse(data=gzip.open("results/2026-12-18_kg_202103_202111/kg.ttl.gz").read().decode(), format="turtle")
```
