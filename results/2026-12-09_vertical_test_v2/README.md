# 2026-12-09 垂直方向のテスト（書き方A での再確認）

要求の垂直関係を「書き方A」（`#ModelingMetadata::Refinement dependency ...`）に直した `vertical_test.sysml` が
SysON で正しく入るかの確認。あわせて、ブロックどうしにも詳細化を貼れるかを試した。
詳しい経緯は Notion の研究ログ（2026/12/09 の作業ログ）を参照。

## 条件

- ツール：Eclipse SysON v2026.11.0
- プロジェクト：`ProjectResearchB_test`（古い `VerticalTest` を削除してから取り込み直した）
- 取り込んだファイル：`models/test/vertical_test.sysml`（書き方A に修正後）

## 結果

| 関係 | 書き方 | 入り方 |
| --- | --- | --- |
| 要求：brakeDistanceReq → stopReq | `#ModelingMetadata::Refinement dependency` | Dependency（client → 具体、supplier → 抽象）。シールは Refinement（外部参照 `58f9c6ee-...`）に解決 |
| ブロック：hydraulicBrake → brake | `#ModelingMetadata::Refinement dependency`（使用どうし） | 同上。ブロックの使用どうしにも詳細化を貼れる |
| ブロック：HydraulicBrake → Brake | `part def HydraulicBrake :> Brake`（定義の特殊化） | Subclassification（subclassifier → 具体、superclassifier → 抽象） |

`VerticalTest` は1つだけ（二重になっていない）。

## ファイル

| ファイル | 中身 |
| --- | --- |
| `syson_elements.json` | 取り込み後の全要素（167要素。vehicle、satisfy_test、refinement_test、vertical_test を含む） |
