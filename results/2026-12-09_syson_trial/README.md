# 2026-12-09 SysON のお試し

本物の SysML v2 モデルを SysON に取り込み、標準 API で取り出したデータの記録。
詳しい経緯と考察は Notion の研究ログ（2026/12/09 の作業ログ「SysON のお試し」）を参照。

## 条件

- ツール：Eclipse SysON v2026.11.0（公式 `docker-compose.yml` の既定値）
- プロジェクト：`ProjectResearchB_test`（「SysML v2」テンプレートで作成。テンプレートが空の `Package1` を作る）
- 取り込んだファイル（この順）：
  1. `sysml2kg/sample/vehicle.sysml`
  2. `models/test/satisfy_test.sysml`
  3. `models/test/vertical_test.sysml`
- 取り出し方：`GET /api/rest/projects/{id}/commits/{id}/elements`（id はプロジェクト ID と同じ）

## ファイル

| ファイル | 中身 |
| --- | --- |
| `syson_elements.json` | 3つのファイルを取り込んだ後に API から取り出した全要素（121要素、JSON-LD にすると 3031 トリプル）。SysON の要素 ID は取り込むたびに変わるため、同じものは再取得できない |

## 取り込み時のメッセージ

- `vehicle.sysml`、`satisfy_test.sysml`：エラーなし
- `vertical_test.sysml`：警告1件
  `[Warning] Unable to resolve name 'refinement' for reference 'type' on element '[FeatureTyping] VerticalTest::<OwningMembership>::<Dependency>::<Annotation>::<MetadataUsage>::<FeatureTyping>'`
  （`#refinement` のメタデータの型が見つからず、依存関係に「詳細化」の印が付かなかった）

## 再現のしかた

```powershell
cd C:\ProjectResearchB\sysml2kg
python fetch_sysml.py --input ..\results\2026-12-09_syson_trial\syson_elements.json
python load_neo4j.py ..\output\model.jsonld --reset
```
