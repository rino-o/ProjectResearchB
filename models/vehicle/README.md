# vehicle（車両モデルの全体ファイルと、SysON 用に書き方を直したコピー）

先輩からもらった車両モデルの全体ファイル（定義 `Definitions` などが入ったもの）と、それを今の SysON で読めるように書き方を直したコピー。
**元のファイルは変えない。** 直すときは `_syson` を付けたコピーを作り、直した規則を下の表に足す。この表は、将来の変換スクリプトの規則表として使う。

## ファイル

| ファイル | 中身 |
| --- | --- |
| `vehicle_model_20210322.sysml` | 2021年3月版の全体ファイル（596行）。中の `VehicleConfiguration_b::PartsTree` と `Requirements` は、`models/sysml_input/` の3月版（部品ツリー・要求）と字下げ以外同じ（2026/12/16 に確かめた） |
| `vehicle_model_20210322_syson.sysml` | 上のコピーの書き方を直したもの（2026/12/16）。直した規則は下の R1〜R9・R11 |
| `vehicle_model_202103_annexB.sysml` | 2021年3月版の全体ファイル。2026/12/17 に先輩から改めてもらったもの（元の名前 `202103_SysML v2 Spec Annex B VehicleModel.sysml`）。`vehicle_model_20210322.sysml` とは**燃費の要求の2行（511・517行）だけ違う**：こちらは `25@[km/L]`・`30@[km/L]`、`vehicle_model_20210322.sysml` と `sysml_input` は `25; //@[mpg]`・`30; //@[mpg]`（単位なし）。どちらが正しい3月版かは先輩に確認中 |
| `vehiclemodell_202104.sysml` | 2021年4月版（2026/12/17 に先輩から改めてもらったものと同じだった） |
| `vehicle_model_202111.sysml` | **2021年11月版の全体ファイル**（1706行、`Definitions` 入り）。2026/12/17 に先輩からもらった（元の名前 `202111_.sysml`）。中の `VehicleConfiguration_b::PartsTree` と `Requirements` は `sysml_input` の11月版（A2・R2）と字下げ以外同じ |
| `vehicle_model_202111_syson.sysml` | 11月版の全体ファイルのコピーの書き方を直したもの（2026/12/17）。直した規則は R1（49か所）・R9（1か所、78行）・R10（1か所、1062行）・R11（1行足した）・R12（元の1085〜1355行をコメントにした）・R13（1か所） |
| `vehicle_model_202209.sysml` | 2022年9月版（2026/12/17 に先輩から改めてもらったものと同じだった） |
| `vehicle_model_202209_syson.sysml` | 2022年9月版の書き方を直したもの（2026/12/10）。直した規則は下の R1・R10 |

## 直した規則（古い書き方 → 今の書き方）

「意味」は、直したことでモデルの意味が変わるかどうか。「確認」は、SysON で読めることを確かめたかどうか。

| 番号 | 古い書き方 | 今の書き方 | 意味 | 使ったファイル | 確認 |
| --- | --- | --- | --- | --- | --- |
| R1 | `import X::*;` | `public import X::*;` | 変わらない（古い版では import した名前が外からも見えていたので public にした） | 202209、20210322（23か所）、202111（49か所） | 202209 で確認済み。20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R2 | `75 @[kg]` | `75 [kg]` | 変わらない（単位の付け方の書き方だけ） | 20210322 | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R3 | 並び `= { a, b, c };` | `= ( a, b, c );` | 変わらない | 20210322（2か所） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし。直す前は3月版の部品ツリーがここ（8行目）で文法エラーになった（`results/2026-12-16_sysml_input_import_check/`） |
| R4 | 部品の中をたどる `fuelTank::fuel::fuelMass` | `fuelTank.fuel.fuelMass` | 変わらない（今は `::` は名前の住所、`.` は部品の中をたどる意味に分かれた） | 20210322（式・接続・bind・flow の端・`satisfy ... by` の右側など） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R5 | `stream a to b;` | `flow a to b;` | 変わらない（キーワードの名前が変わった。推測） | 20210322（3か所） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R6 | `requirement id '1' name` | `requirement <'1'> name` | 変わらない（短い名前の書き方） | 20210322（4か所） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R7 | `alias ISQ::TorqueValue as Torque;` | `alias Torque for ISQ::TorqueValue;` | 変わらない（順番が逆になった） | 20210322（1か所） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R8 | `individual def X :> Y;` | `individual part def X :> Y;` | 変わらない見込み（どれも部品の定義の個体。推測） | 20210322（9か所） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R9 | `do vehicle::senseTemperature(out temp);` | `do vehicle.senseTemperature;` | **変わる**：`out temp` の受け取りが消える。`temp` は引用符つきの名前 `'when(temp>vehicle::Tmax)'` の中にしか出てこないので、検査には影響しない見込み。元の行はコメントに残した | 20210322（1か所、`States` の中）、202111（1か所、`Vehicle` の定義の中の状態） | 20210322 の1回目の取り込み（2026/12/16）で文法エラー・関係する警告なし |
| R10 | 接続の端の後ろの多重度 `connect a [1] to b [1];` | `connect [1] a to [1] b;` | 変わらない | 202209（6か所）、202111（1か所） | 202209 で確認済み |
| R11 | `sum(...)` を `import ScalarFunctions::*;` で使う | `public import NumericalFunctions::*;` を足す（元の import は残す） | 変わらない（今の標準ライブラリでは `sum` が `NumericalFunctions` にある。GitHub の SysML-v2-Release で確かめた） | 20210322・202111（1行ずつ足した） | 20210322 の2回目の取り込み（2026/12/16）で `sum` の警告が消えた |
| R12 | 研究で使わないパッケージの中に、今の文法で読めない書き方が多い（例：`calc def F (a: Real, b: Real) : Real { ... }` のような引数の書き方） | そのパッケージの各行の頭に `//R12 ` を付けてコメントにする | **変わる**：そのパッケージがモデルから消える。部品ツリー・要求には関係しない場所に限る | 202111（`VehicleAnalysis`・`VehicleVerification`、元の1085〜1355行） | 未確認 |
| R13 | 論理の「かつ」 `a && b` | `a and b` | 変わらない | 202111（1か所、`SafetyandSecurityGroups` の `filter`） | 未確認 |

### 直していないもの（意図して残した）

- 名前の住所としての `::`（`ISQ::mass`、`Vehicle::mass`、`ActionTree::providePower::generateTorque`、`vehicleSpecification::vehicleMassRequirement` など）。持ち主の中の要素を名前で指しているだけなので、今の書き方でも正しい（推測）
- 引用符つきの名前の中の `::`（`'at(vehicle::maintenanceTime)'` など）。名前の一部なので変えない
- `import NonScalarValues::SampledFunctionValue;`：今の標準ライブラリにはない（1回目の取り込みで警告）。分析（`FuelEconomyAnalysisModel`）の中だけで、研究で使う部分（部品ツリー・要求）には関係しないので残した
- 引用符つきの名前を `accept` で使うところ（`accept 'at(vehicle::maintenanceTime)'` など2か所）：名前の中の `::` のせいで SysON が見つけられない（推測）。状態（`States`）の中だけなので残した
- 分析の制約の中の `v_avg`（2か所）：見つからない警告が出る。分析の中だけなので残した
