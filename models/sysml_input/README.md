# sysml_input（2021年3月 → 11月の修正の入力一式）

先輩からもらった zip（`sysml_input.zip`、2026/12/10）をそのまま展開したもの。
2021年3月版から2021年11月版への修正を対象に、齟齬を検出するための入力。

| フォルダ・ファイル | 中身 | 備考 |
| --- | --- | --- |
| `block_sysml/202103_vehicleb_partstree.sysml` | 2021年3月版の vehicle_b の部品ツリー（`package PartsTree`） | もとの `models/sysml_repo/` の同名ファイルと字下げ以外は同じだった（重複していた方は 2026/12/10 に `_to_delete/` へ移した） |
| `block_sysml/202111_vehicleb_partstree.sysml` | 2021年11月版の vehicle_b の部品ツリー | もとの `models/sysml_repo/` の同名ファイルと字下げ以外は同じだった（重複していた方は 2026/12/10 に `_to_delete/` へ移した） |
| `block_svg/202103_vehicleb_partstree.svg` | 2021年3月版の部品ツリーの図 | もとの `models/sysml_repo/` の同名ファイルとは中身が少し違う（そちらは `models/vehicle_b_other/202103_vehicleb_partstree_from_sysml_repo.svg` に残した） |
| `block_svg/202111_vehicleb_partstree.svg` | 2021年11月版の部品ツリーの図 | もとの `models/sysml_repo/` の同名ファイルと同じだった（重複していた方は `_to_delete/` へ移した） |
| `requirement/202103_req.sysml` | 2021年3月版の要求（`package Requirements`：vehicleSpecification、engineSpecification と satisfy 3つ） | 新しく増えたファイル |
| `requirement/202111_req.sysml` | 2021年11月版の要求（`package Requirements`：vehicleSpecification、engineSpecification。satisfy は部品ツリー側に書かれている） | zip では空だったので、2026/12/10 に中身を入れた |

## 注意

- どのファイルも1つのパッケージだけを切り出したもので、`Vehicle` などの定義（`Definitions`）、`ActionTree`、`States` は入っていない。単独で SysON に取り込むと名前が解決できない
- 2021年版の書き方（`::` での特徴のたどり、`@[kg]` の単位、`{ ... }` の並び、`requirement id '1' ...` など）なので、SysON で読むには書き方の変換が必要になる見込み
