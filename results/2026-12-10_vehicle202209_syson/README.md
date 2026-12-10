# 2026-12-10 vehicle_model_202209.sysml の SysON への取り込み

先輩からもらったモデル `models/vehicle/vehicle_model_202209.sysml`（1549行）を SysON に取り込み、標準 API で取り出したデータの記録。
**使うデータは `vehicle202209_syson_elements.json`**（直したコピー `models/vehicle/vehicle_model_202209_syson.sysml` を取り込んだもの。モデル全体が入っている）。

経緯：元ファイルは2022年版の書き方のため、SysON では636行目の文法エラーで後ろが捨てられ、import もほとんど解決できなかった（`vehicle202209_elements.json`・`vehicle202209_original_elements.json` はその記録）。書き方を直したコピーを作って取り込み直した。

## 条件

- ツール：Eclipse SysON v2026.11.0（公式 `docker-compose.yml` の既定値）
- プロジェクト ID：`f2787778-36dd-4164-afae-9ade7b54a4e9`
- 取り出し方：`curl.exe -o output\vehicle202209_elements.json "http://localhost:8080/api/rest/projects/<ID>/commits/<ID>/elements"`（コミット ID はプロジェクト ID と同じ）
- 取り出しにかかった時間：約2分40秒（4.66MB。その間 SysON の CPU は約185%、メモリは約960MB／上限5.8GB）

## ファイル

| ファイル | 中身 |
| --- | --- |
| `import_report_original.txt` | 元ファイルを新しいプロジェクトに取り込み直したときに SysON が出したメッセージ（SysON 側で途中が省略されている） |
| `vehicle202209_original_elements.json` | 元ファイルだけを新しいプロジェクト（`4a20e32f-3234-492c-9cd1-4b84f24f963e`）に取り込んで取り出した全要素（2305要素、74種類、61607 トリプル）。テストモデルは入っていない。636行目で止まっている |
| `vehicle202209_syson_elements.json` | **使うデータ**。直したコピーを取り込んで取り出した全要素（6218要素、108種類、198143 トリプル） |
| `vehicle202209_elements.json` | API から取り出した全要素（2468要素、78種類）。JSON-LD にすると 65614 トリプル。SysON の要素 ID は取り込むたびに変わるため、同じものは再取得できない |

## 数

| 項目 | 数 |
| --- | --- |
| 要素 | 2468（`fetch_sysml.py` の出力と一致） |
| 要素の種類 | 78 |
| トリプル（rdflib） | 65614 |
| 多い種類 | OwningMembership 289、FeatureMembership 255、FeatureValue 162、FeatureTyping 157、ParameterMembership 151 |
| PartDefinition / PartUsage | 44 / 31 |
| RequirementDefinition / RequirementUsage | 11 / 9 |
| SatisfyRequirementUsage | 3 |
| Dependency | 5 |

## わかった問題

### 1. テスト用のモデルが混ざっている

一番上のパッケージは `SimpleVehicleModel` のほかに `Vehicle`・`SatisfyTest`・`VerticalTest`・`RefinementTest`・`Package1` があった。テスト用のプロジェクトに取り込んだため。
satisfy 3つ・Dependency 5つ・RequirementUsage 9つは、**すべてテスト用モデルのもの**で、`SimpleVehicleModel` のものは0。

### 2. `SimpleVehicleModel` の取り込みが途中で止まっている

`VehicleConfiguration_b::PartsTree::vehicle_b::rearAxleAssembly` の `interface wheelToleftHalAxleInterface`（元ファイル 631〜632行目）が、入っている最後の要素。
その次の `interface wheelTorightHalAxleInterface`（633行目）から後ろが入っていない。入っていないもの：

- `vehicle_b` の残り（`starterMotor`、`engine`、`transmission` など）
- `satisfy Requirements::engineSpecification by vehicle_b.engine`（648行目）、`satisfy Requirements::vehicleSpecification by vehicle_b`（715行目）
- `VehicleConfiguration_b::Requirements`（要求と `#derivation`）
- `Engine4Cyl_Variant`（`#refinement dependency`、901行目）
- `WheelHubAssemblies` から最後の `Views_Viewpoints` まで（VehicleAnalysis、VehicleVerification、MissionContext など）

原因：取り込み中の読み込み表示がずっと続いたため、取り込みを途中で止めた。止めた時点までに入った分だけが残ったと考えられる。631〜634行目の `connect a [1] to b [1];`（2022年版の書き方）で止まっていた可能性も残るので、取り込み直しで確かめる。

## 次にやること

- 新しい専用プロジェクトを作り、取り込み時のメッセージ（エラー・警告）を記録する
- 止まる場所を確かめ、元ファイルのコピー（`vehicle_model_202209_syson.sysml`）だけを直して取り込み直す。元ファイルは変えない

## 取り込み直し（元ファイル、新しいプロジェクト）の結果

取り込みは最後まで終わったが、メッセージ（`import_report_original.txt`）に次の2つが出た。

1. **文法エラー（636行目）**：`connect rearWheel1.lugNutCompositePort [1] to ... [1];` で `Expecting token of type 'to' but found '['`。接続の端の後ろに多重度を書く2022年版の書き方を、今の文法では読めない。「The elements that follow it may be missing」とあり、ここから後ろは捨てられる。同じ書き方が 638・917・932・934・963 行目にもある
2. **`An Import must have explicit visibility`（55か所すべての `import`）**：今の仕様では `public import` / `private import` と書く必要がある。あわせて `Vehicle`・`Real`・`ISQ` など、import 経由の名前の多くが `Could not resolve reference` になっている

## 直したコピー

`models/vehicle/vehicle_model_202209_syson.sysml`（元ファイルは変えていない。変更は61行）

- `import` 55か所 → `public import`（2022年版で import 先の名前が外からも見えていた動きに合わせるため public にした）
- `connect` 6か所：多重度を端の前に移した（例：`connect [1] rearWheel1.lugNutCompositePort to [1] rearAxle.leftHalfAxle.shankCompositePort;`）

## 元ファイルだけの取り込み（2回目）の数

- プロジェクト ID：`4a20e32f-3234-492c-9cd1-4b84f24f963e`（一番上のパッケージは `SimpleVehicleModel` とテンプレートの `Package1` だけ）
- 取り出し：約2分15秒、4.37MB
- 要素 2305、種類 74、トリプル 61607（rdflib）
- `import` はすべて `visibility: private` で入っていた（元ファイルの書き方のまま）
- 1回目と同じく、636行目（`wheelTorightHalAxleInterface` の手前）で止まっている。`engine` 以降、satisfy（0）、要求の使用（0）、Dependency（0）は入っていない
- `FeatureTyping` 131 のうち 54 は型が空（名前が解決できなかった）

## 直したコピーの取り込み（1回目）

文法エラーはなくなり、警告は14件（座標系の型、`positionVector`、`lugNutPort1` などの解決できない参照）。研究に関係するのは `Unable to resolve name 'refinement'`（`Engine4Cyl_Variant` の `#refinement dependency`）の1件で、短い名前は SysON で解決できないため、コピーの901行目を `#ModelingMetadata::Refinement dependency` に直した（変更は合計62行）。

## 直したコピーの取り込み（2回目・完成版）

- プロジェクト ID：`4a20e32f-3234-492c-9cd1-4b84f24f963e`（前に取り込んだモデルを削除してから、同じプロジェクトに取り込み直した。一番上のパッケージは `SimpleVehicleModel` 1つとテンプレートの `Package1` だけ）
- 取り込んだファイル：`models/vehicle/vehicle_model_202209_syson.sysml`（901行目の `#refinement` も正式名に直した版）
- 取り出し：**約12分40秒**、13.15MB（元ファイルの途中まで＝2305要素では約2分15秒だった。要素数は約2.7倍、時間は約5.6倍）
- `fetch_sysml.py --input output\vehicle202209_syson_elements.json --out output\vehicle202209_syson.jsonld`

### 数

| 項目 | 数 |
| --- | --- |
| 要素 | 6218 |
| 要素の種類 | 108 |
| トリプル（rdflib） | 198143 |
| 2段目のパッケージ | 11（Definitions、VehicleConfigurations、VehicleAnalysis、VehicleVerification、MissionContext、Views_Viewpoints など。元ファイルの全パッケージ） |
| PartDefinition / PartUsage | 44 / 114 |
| RequirementDefinition / RequirementUsage | 5 / 18 |
| SatisfyRequirementUsage | 3 |
| Dependency | 2 |
| MetadataUsage | 16 |
| ConnectionUsage / InterfaceUsage / AllocationUsage | 11 / 12 / 7 |
| 型が空の FeatureTyping | 4 / 292（元ファイルのままでは 54 / 131） |

### 研究に関係する中身

- **satisfy 3つ**：
  - `satisfy Requirements::engineSpecification by vehicle_b.engine`（要求 `engineSpecification`）
  - `satisfy Requirements::vehicleSpecification by vehicle_b`（要求 `vehicleSpecification`）
  - `Views_Viewpoints` の中の `satisfy requirement sv:SafetyViewpoint`（ビューが視点を満たす。要求と設計の satisfy ではない）
- **`satisfyingFeature` が埋まっていた**（テストモデルでは空だった）。ただし指しているのは `vehicle_b.engine` などの満たす側ではなく、要求の主語の参照（`engineSpecification::engine1`、`vehicleSpecification::vehicle`）。満たす側として使えるかは要確認
- **詳細化**：`engine4Cyl → vehicle_b::engine` の Dependency に Refinement のメタデータが付いた（メタデータの定義の ID はテストで Refinement だったものと同じ `58f9c6ee-...`）
- もう1つの Dependency は `vehicleSpecification → marketSurvey`（要求が市場調査に依存）
- `#derivation`（要求の導出のつながり）は取り込み時の警告なし。どの要素になったかは未確認
