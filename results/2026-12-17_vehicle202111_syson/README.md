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
