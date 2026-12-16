# 2026-12-16 3月版の全体ファイル（書き方を直したコピー）の SysON への取り込み

`models/vehicle/vehicle_model_20210322.sysml`（2021年3月版の全体ファイル）の書き方を直したコピー `models/vehicle/vehicle_model_20210322_syson.sysml` を SysON に取り込んだ記録。
このファイルの `VehicleConfiguration_b::PartsTree` と `Requirements` は、`models/sysml_input/` の3月版（A1・R1）と字下げ以外同じ。直した規則は `models/vehicle/README.md`。

## 条件

- ツール：Eclipse SysON v2026.11.0（`tools/syson/docker-compose.yml` の既定値）
- プロジェクト：新しい空のプロジェクト
- プロジェクト ID：`d18bf395-7922-4c4b-a12a-dd8d9656a940`（2回目の取り込みのプロジェクト。コミット ID も同じ）

## 1回目（規則 R1〜R9 で直したもの）

ファイル：`import_report_try1.txt`（SysON が出したメッセージの全文）

- **文法エラー：0件**（直す前は `sysml_input` の3月版の部品ツリーが8行目で止まっていた）
- 名前が見つからない警告：8件

| 警告 | 件数 | 場所 | 研究で使う部分か | 対応 |
| --- | --- | --- | --- | --- |
| `sum` | 2 | `vehicle_a`・`vehicle_b` の `dryMass = sum(partMasses)` | **使う**（A1 の部品ツリー） | 規則 R11 を足した（`public import NumericalFunctions::*;`）。2回目で確かめる |
| `NonScalarValues::SampledFunctionValue`、`SampledFunctionValue` | 2 | `FuelEconomyAnalysisModel` | 使わない（分析） | 残した |
| `'at(vehicle::maintenanceTime)'`、`'when(temp>vehicle::Tmax)'` | 2 | `States` の `accept` | 使わない（状態） | 残した。引用符つきの名前の中の `::` を SysON が名前の区切りとして読んでいる可能性（推測） |
| `v_avg` | 2 | `FuelEconomyAnalysisModel` の制約の中 | 使わない（分析） | 残した |

## 2回目（R11 を足したもの）

ファイル：`import_report_try2.txt`（SysON が出したメッセージの全文）。1回目のモデルを消した同じプロジェクトに取り込み直した

- 文法エラー：0件
- 名前が見つからない警告：6件。`sum` の2件が消え、残りは1回目と同じ6件（分析と状態の中だけ。研究で使う部品ツリー・要求には警告なし）
- **このプロジェクトを3月版（R1・A1）の取り出しに使う**

## JSON の取り出し

- コマンド：`curl.exe -o output\vehicle20210322_syson_elements.json "http://localhost:8080/api/rest/projects/d18bf395-7922-4c4b-a12a-dd8d9656a940/commits/d18bf395-7922-4c4b-a12a-dd8d9656a940/elements"`
- かかった時間：約1分3秒、4.24MB
- ファイル：`vehicle20210322_syson_elements.json`。SysON の要素 ID は取り込むたびに変わるため、同じものは作り直せない

## 数（`fetch_sysml.py --input` で JSON-LD にしたもの。2026/12/16）

| 項目 | 数 |
| --- | --- |
| 要素 | 2194 |
| 要素の種類 | 69 |
| トリプル（rdflib） | 60739 |
| 一番上のパッケージ | `VehicleModel` と、SysON のテンプレートの空の `Package1` |
| PartDefinition / PartUsage | 33 / 28（`vehicle_a` の部品も含む） |
| PortUsage | 29 |
| RequirementDefinition / RequirementUsage | 5 / 9 |
| SatisfyRequirementUsage | 3（`vehicleMassRequirement`・`vehicleFuelEconomyRequirements` を `vehicle_b` が、`torqueGeneration` を `vehicle_b.engine` が満たす。元のファイルの3つと一致） |
| ConnectionUsage / InterfaceUsage / BindingConnectorAsUsage / FlowUsage | 4 / 1 / 4 / 3 |
| Dependency | 1（`vehicleSpecification` → `marketSurvey`） |

## わかったこと：満たす関係の「満たす側」がどこに入っているか

研究ログのやること「`satisfyingFeature` が何を指しているか」を、この JSON と 2022年版の JSON（`results/2026-12-10_vehicle202209_syson/vehicle202209_syson_elements.json`）で確かめた。

| | この3月版 | 2022年版 |
| --- | --- | --- |
| `satisfyingFeature` | 3つとも**空** | 要求の主語（`engineSpecification::engine1`、`vehicleSpecification::vehicle`）を指していた。満たす側の部品ではない |

- 満たす側の部品（`by` の右側）は、`satisfy` の `subjectParameter`（主語）→ `FeatureValue`（値）→ `FeatureReferenceExpression` の `referent` に入っていた
- `by vehicle_b` の `referent` は `Requirements::vehicle_b_SpecificationContext::vehicle_b`。これは部品ツリーの `vehicle_b` そのものではなく、`part redefines vehicle_b;` で作った別の要素。部品ツリーの `vehicle_b` に着くには、上書き（`Redefinition`）をもう1歩たどる必要がある
- `by vehicle_b.engine` の `referent` は名前のない `Feature`。その `chainingFeature`（鎖）は `[Requirements::vehicle_b_SpecificationContext::vehicle_b, PartsTree::vehicle_b::engine]` の2つで、**最後の1つが部品ツリーの `engine` そのもの**だった（2026/12/16 に確かめた）
- `by vehicle_b` の場合、要求のパッケージの `vehicle_b` の `ownedRedefinition`（上書き）の `redefinedFeature` が部品ツリーの `vehicle_b`

まとめると、満たす側の部品への道は次の2通り。

```txt
satisfy ─subjectParameter→ 主語 ─(ownedRelationship)→ FeatureValue ─value→ FeatureReferenceExpression ─referent→ X
  X が名前のある部品（by vehicle_b）     : X ─ownedRedefinition→ Redefinition ─redefinedFeature→ 部品ツリーの部品
  X が名前のない Feature（by vehicle_b.engine）: X ─chainingFeature→ 鎖の最後の要素 = 部品ツリーの部品
```

**注意**：`chainingFeature` は順番に意味がある（最後が行き先）が、JSON-LD を RDF にすると、ふつうの配列は順番のない集まりになる（JSON-LD の決まり。`fetch_sysml.py` は `@list` を使っていない）。RDF の上で「最後の要素」を選ぶには、順番を残す工夫か、別の見分け方（例：部品ツリーの中にある方）が必要
- したがって、満たす関係のルールは `satisfyingFeature` を使わず、上の道筋をたどる必要がある。上の層（平坦化した矢印）を足すかどうかの判断材料になる
