# 2026-12-16 3月版の全体ファイル（書き方を直したコピー）の SysON への取り込み

`models/vehicle/vehicle_model_20210322.sysml`（2021年3月版の全体ファイル）の書き方を直したコピー `models/vehicle/vehicle_model_20210322_syson.sysml` を SysON に取り込んだ記録。
このファイルの `VehicleConfiguration_b::PartsTree` と `Requirements` は、`models/sysml_input/` の3月版（A1・R1）と字下げ以外同じ。直した規則は `models/vehicle/README.md`。

## 条件

- ツール：Eclipse SysON v2026.11.0（`tools/syson/docker-compose.yml` の既定値）
- プロジェクト：新しい空のプロジェクト
- JSON の取り出しはまだしていない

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

未実施。
