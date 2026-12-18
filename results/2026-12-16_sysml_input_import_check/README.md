# 2026-12-16 sysml_input の部品ツリーをそのまま SysON に取り込んだ確認

`models/sysml_input/block_sysml/` の 2021年3月版・11月版の部品ツリーを、**元のファイルのまま**（書き方を直さず、定義も足さずに）SysON に取り込み、何が起きるかを確かめた記録。
それまで「定義がないと SysON で読み込めない」と書いていたが、試した結果ではなく推測だったため、事実で確かめた。

## 条件

- ツール：Eclipse SysON v2026.11.0（`tools/syson/docker-compose.yml` の既定値）
- プロジェクト：月ごとに新しい空のプロジェクトを作った（11月版は `check_202111_partstree`）。テスト用のモデルは混ざっていない
- 入力（元のファイルのまま）
  - `models/sysml_input/block_sysml/202103_vehicleb_partstree.sysml`（120行）
  - `models/sysml_input/block_sysml/202111_vehicleb_partstree.sysml`（169行）
- 要求のファイル（`requirement/`）は入れていない
- JSON の取り出しはしていない

## ファイル

| ファイル | 中身 |
| --- | --- |
| `import_report_202103_partstree.txt` | 3月版を取り込んだときに SysON が出したメッセージの全文 |
| `import_report_202111_partstree.txt` | 11月版を取り込んだときに SysON が出したメッセージの全文 |
| `syson_tree_202111_partstree.png` | 11月版を取り込んだあとの SysON の画面（左のツリーと、`vehicle_b` の詳細） |

## 結果

| | 3月版 | 11月版 |
| --- | --- | --- |
| 文法エラー | **あり**（8行目。ここから後ろは捨てられる） | なし |
| 名前が見つからない警告 | あり（`Vehicle`・`fuelTank`・`sum` など） | 112件 |
| 取り込まれた中身 | `vehicle_b` と最初の数個の属性だけ（推測。8行目から後ろが捨てられるため） | 部品ツリーは最後まで入った。ただし型（`Typed by`）が空 |

### 3月版：文法エラー（8行目）

`Expecting token of type '}' but found ','`。メッセージに「The elements that follow it may be missing from the imported model」とある。

原因は 2021年の古い書き方（ファイルで確かめた）：

- 並びの書き方：`attribute partMasses = { fuelTank::mass, frontAxleAssembly::mass, ... };`。今の書き方は `( ... )`
- 部品の中をたどる書き方：`fuelTank::fuel::fuelMass`。今の書き方は `fuelTank.fuel.fuelMass`。こちらは文法エラーにはならないが、名前が見つからない原因になる

### 11月版：文法エラーなし、名前が見つからない警告が112件

11月版はすでに `( ... )` と `.` の新しい書き方で書かれていた。112件はすべて `Unable to resolve name`。参照の種類ごとの数：

| 参照の種類 | 件数 | 意味 |
| --- | --- | --- |
| `type` | 51 | 型（`Vehicle`・`Engine`・`FuelCmdPort` など）が見つからない |
| `redefinedFeature` | 27 | 定義の中の項目を上書きしようとしたが、元の項目が見つからない |
| `chainingFeature` | 19 | `engine.drivePwrPort` のようにたどる先（ポートなど）が見つからない |
| `referencedFeature` | 11 | `ActionTree::providePower`・`Requirements::vehicleSpecification` などが見つからない |
| `memberElement` | 2 | `Colors::red`・`cargoMass` |
| `conjugatedPortDefinition` | 1 | `SetSpeedPort` |
| `subsettedFeature` | 1 | `distancePerVolume` |

見つからなかった名前の出どころ（分類は推測）：

| 足りないもの | 例 | どこにあるはずか |
| --- | --- | --- |
| 部品・ポートなどの定義 | `Vehicle`、`Engine`、`StarterMotor`、`CruiseController`、`FuelCmdPort` | 11月版の `Definitions`（手元にない） |
| 定義の中の項目 | `drivePwrPort`、`clutchPort`、`fuelOutPort`、`dryMass`、`fuelMass` | 同上 |
| 振る舞い・状態 | `ActionTree::providePower`、`vehicleStates` | 11月版の `ActionTree`・`States`（手元にない） |
| 要求 | `Requirements::vehicleSpecification`、`Requirements::engineSpecification` | `models/sysml_input/requirement/202111_req.sysml`（手元にある。同じプロジェクトに入れれば解決する見込み） |
| 標準ライブラリ | `sum`、`Real` | SysON に入っているが、`import` が書かれていないため見えていない（推測） |

## わかったこと

- 「定義がないと取り込めない」は正しくなかった。正しくは「11月版は取り込めるが、型や参照が抜けた中身になる」「3月版は古い書き方のため途中で止まる」
- 2つの月で書き方の時代が違う。書き方を直す作業は主に3月版で必要
- 定義がないままだと、部品の名前と親子関係は入るが、型（`part def`）とポートがつながらない。研究で見る「定義の変化」と接続（V5）が見えないので、定義が必要
- 3月版の定義は `models/vehicle/vehicle_model_20210322.sysml` にある（この中の部品ツリーと要求は `sysml_input` の3月版と字下げ以外同じ）。ただしこれも古い書き方
- 11月版の定義は手元にない（先輩に依頼する）

## 再現のしかた

1. `cd tools/syson` → `docker compose up -d`。開けるまで30秒〜1分かかる
2. http://localhost:8080 で新しい空のプロジェクトを作る
3. 上の入力ファイルを元のまま取り込む。取り込みのメッセージをダウンロードする
