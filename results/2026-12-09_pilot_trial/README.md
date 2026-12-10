# 2026-12-09 パイロット実装のお試し（SysON との比較役）

SysON の出力が正しいかを確かめる比較役として、パイロット実装（API サーバー＋Jupyter）を動かし、
同じ `vehicle.sysml` を公開して標準 API から取り出した記録。
詳しい経緯は Notion の研究ログ（2026/12/09 の作業ログ「パイロット実装の再開」）を参照。

## 条件

- API サーバー：SysML-v2-API-Services 2024-02（イメージ `sysml.api:2024-02`、2026/12/03 にビルド）
- Jupyter：SysML v2 Release 2024-05（イメージ `sysml.jupyter:2024-05`、2026/12/09 に `tools/pilot_local/Dockerfile.jupyter` でビルド）
- データベース：postgres:15
- 起動設定：`tools/pilot_local/docker-compose.yml`
- 手順：Jupyter（SysML カーネル）で `vehicle.sysml` を実行 → `%publish Vehicle`
  （送り先は手元の API サーバー `http://sysmlapiserver:9000`。外部には送っていない）
- 取り出し方：`GET /projects/{projectId}/commits/{commitId}/elements?page[size]=1000`（`Accept: application/ld+json`）
  - projectId：`264a1c58-7899-4a5c-ae4a-1238a85d346e`（プロジェクト名 `Vehicle Wed Dec 09 14:49:42 UTC 2026`）
  - commitId：`433ff0f8-bf60-422f-a244-17d8efb18d0e`

## ファイル

| ファイル | 中身 |
| --- | --- |
| `pilot_elements_vehicle.json` | `vehicle.sysml` を公開して取り出した全要素（64要素、RDF にすると 1662 トリプル） |
| `pilot_elements_vertical_test.json` | `vertical_test.sysml`（書き方A の最終版）を公開して取り出した全要素（76要素、`@context` 付き）。2026/12/10 に取り出し |
| `pilot_elements_satisfy_test.json` | `satisfy_test.sysml` を公開して取り出した全要素（33要素、`@context` 付き）。`tools/pilot_local/save_elements.py` で取り出し |

## SysON との比較（同じ vehicle.sysml）

| 項目 | パイロット実装 | SysON |
| --- | --- | --- |
| `@context` | 付いてくる（各要素に。`@vocab` は `http://omg.org/ns/sysml/v2/metamodel#`） | 付いてこない |
| 要素数（Vehicle パッケージ分） | 64 | 47 |
| 1要素あたりの項目数（平均） | 約58 | 約59 |
| パイロット実装にだけある要素 | Multiplicity 6、OwningMembership が6多い、ReturnParameterMembership 2、DataType 1、Feature 1、ReferenceUsage が1多い | — |
| 片方にだけある項目 | `isReadOnly`、`lifeClass` | `crossFeature`、`isConstant`、`isVariable`、`mayTimeVary` など（新しい版の仕様の項目） |

パイロット実装の出力は、そのままでも `fetch_sysml.py` 経由でも、rdflib で同じ 1662 トリプルとして読めた。

## satisfy の比較（satisfy_test.sysml）

| 項目 | パイロット実装 | SysON |
| --- | --- | --- |
| `satisfiedRequirement`（要求側） | `maxSpeed` を直接指す | `maxSpeed` を直接指す |
| `satisfyingFeature`（ブロック側） | **`engine` を直接指す** | 空（null）。「主語の欄 → 式 → referent」と3歩たどる必要がある |

`satisfyingFeature` は他の情報から計算される項目で、パイロット実装は計算して出力し、SysON は出力しない。

## うまくいかなかったこと

- API サーバーがメモリ不足で2回強制終了した（ログの最後に `Killed`）。Jupyter を止めて API サーバーだけにすると取り出せた
- `vertical_test.sysml` は、API サーバーが止まっている間に公開したため、中身（コミット）が空のプロジェクトしかできなかった
- → 2026/12/10 に、Docker が使えるメモリを 2GB → 6GB に増やしてから公開し直し、取り出せた（下の「詳細化の比較」）

## 詳細化の比較（vertical_test.sysml、書き方A）

| 項目 | パイロット実装 | SysON |
| --- | --- | --- |
| 要求どうしの詳細化（brakeDistanceReq → stopReq） | シールが `ModelingMetadata::Refinement` に解決 | 同じく解決 |
| ブロックどうしの詳細化（hydraulicBrake → brake） | シールが `ModelingMetadata::Refinement` に解決 | 同じく解決 |
| シールの定義そのもの | 出力に含まれる（`MetadataDefinition ModelingMetadata::Refinement`） | 含まれない（ID だけの外部参照） |
| satisfy の `satisfyingFeature` | 2つとも、ブロックを直接指す | 空 |
