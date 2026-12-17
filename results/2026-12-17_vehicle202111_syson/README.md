# 2026-12-17 11月版の全体ファイル（書き方を直したコピー）の SysON への取り込み

`models/vehicle/vehicle_model_202111.sysml`（2021年11月版の全体ファイル、2026/12/17 に先輩から入手）の書き方を直したコピー `models/vehicle/vehicle_model_202111_syson.sysml` を SysON に取り込んだ記録。
このファイルの `VehicleConfiguration_b::PartsTree` と `Requirements` は、`models/sysml_input/` の11月版（A2・R2）と字下げ以外同じ。直した規則は `models/vehicle/README.md`。

## 条件

- ツール：Eclipse SysON v2026.11.0（`tools/syson/docker-compose.yml` の既定値）

## 取り込みの記録

| 回 | 直した規則 | 結果 | ファイル |
| --- | --- | --- | --- |
| 1 | R1・R10・R11 | 79行目で文法エラー（`do senseTemperature (out temp);`）。後ろが捨てられ、名前が見つからない警告が大量に出た | `import_report_try1.txt` |
| 2 | ＋R9 | 1163行目で文法エラー（`calc def FuelConsumption (a: Real, ...) :> ... { }` の古い引数の書き方）。分析のパッケージ `VehicleAnalysis` の中 | `import_report_try2.txt` |
| 3 | ＋R12（`VehicleAnalysis`・`VehicleVerification` をコメントにした） | 1658行目で文法エラー（`filter @Safety && Safety::isMandatory;` の `&&`）。`SafetyandSecurityGroups` の中で、ほぼ最後の部分。名前が見つからない警告は15件（定義の中の単位・座標系・状態の遷移など。部品ツリー・要求には出ていない） | `import_report_try3.txt` |
| 4 | ＋R13（`&&` → `and`） | **文法エラー0件**。名前が見つからない警告は15件で、try3 と同じもの（単位 `DerivedUnit`、座標系、`positionVector` などの再定義、状態の遷移の条件）。どれも定義（`Definitions`）と `MissionContext` の中で、部品ツリー（`VehicleConfiguration_b`）と要求には出ていない | `import_report_try4.txt` |

## JSON の取り出し（2026/12/17）

- プロジェクト ID：`721039b8-c8c5-4eba-acb3-7451a2dc3fa7`（4回目の取り込み）
- コマンド：`curl.exe -o output\vehicle202111_syson_elements.json "http://localhost:8080/api/rest/projects/721039b8-c8c5-4eba-acb3-7451a2dc3fa7/commits/721039b8-c8c5-4eba-acb3-7451a2dc3fa7/elements"`
- かかった時間：約9分12秒、10.77MB
- ファイル：`vehicle202111_syson_elements.json`。SysON の要素 ID は取り込むたびに変わるため、同じものは作り直せない

## 数（`fetch_sysml.py --input` で JSON-LD にしたもの。2026/12/17）

| 項目 | 数 |
| --- | --- |
| 要素 | 5130 |
| 要素の種類 | 97 |
| トリプル（rdflib） | 160199 |
| 公式の語彙にない名前 | 1（`isNonunique`。3月版と同じ） |
| PartDefinition / PartUsage | 58 / 119 |
| PortUsage | 104 |
| RequirementDefinition / RequirementUsage | 5 / 13 |
| SatisfyRequirementUsage | 3（部品ツリーの中に2つ：`engineSpecification` を `vehicle_b.engine` が、`vehicleSpecification` を `vehicle_b` が満たす。元のファイルの650行目・729行目と一致。残りの1つは `Views_Viewpoints` の中の `satisfy requirement sv:SafetyViewpoint;` で、研究の範囲の外） |
| ConnectionUsage / InterfaceUsage / BindingConnectorAsUsage / FlowUsage | 15 / 7 / 7 / 9 |
| Dependency | 1 |

## わかったこと：満たす側のたどり方が3月版と少し違う

- 満たす側までの道（satisfy ─subjectParameter→ … ─referent→ X）は3月版と同じ
- ただし11月版では `satisfy` が部品ツリーの中に書かれているので、`by vehicle_b` の X は**部品ツリーの `vehicle_b` そのもの**だった。3月版のように上書き（`Redefinition`）をもう1歩たどる必要はない
- `by vehicle_b.engine` は3月版と同じく、名前のない Feature の `chainingFeature`（`vehicle_b`、`vehicle_b::engine`）の最後が部品ツリーの部品
- つまり、満たす側を見つける SHACL のルールは「上書きがあればたどる、なければそのまま」の両方に対応する必要がある
