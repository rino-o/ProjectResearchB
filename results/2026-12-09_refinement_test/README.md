# 2026-12-09 詳細化（refinement）の書き方のテスト

`#refinement`（短い名前）が SysON で解決できなかったため、書き方を変えて試した記録。
詳しい経緯と考察は Notion の研究ログ（2026/12/09 の作業ログ「詳細化の書き方のテスト」）を参照。

## 条件

- ツール：Eclipse SysON v2026.11.0
- プロジェクト：`ProjectResearchB_test`（前のテストと同じプロジェクトに追加で取り込み）
- 取り込んだファイル：`models/test/refinement_test.sysml`
- 事前確認：SysON の標準ライブラリに `ModelingMetadata::Refinement`（短い名前 `refinement`）があることを Explorer で確認

## 試した書き方

| パターン | 書き方 | 結果 |
| --- | --- | --- |
| （前回）短い名前 | `#refinement dependency ...`（`vertical_test.sysml`） | 警告が出て、シールの型が空（解決できない） |
| A | `#ModelingMetadata::Refinement dependency refineA from ... to ...;` | 解決できた |
| B | `dependency refineB ... { metadata ModelingMetadata::Refinement; }` | 解決できた |
| C | `dependency refineC ... { @ModelingMetadata::Refinement; }` | 解決できた |

A・B・C の MetadataUsage の型は、どれも同じ ID `58f9c6ee-0dbe-530f-b7ee-800c71866e29` を指している。
この要素は標準ライブラリ側にあるため、`elements` の一覧には含まれない（外部参照）。

## 取り込み時のメッセージ

- `refinement_test.sysml`：「The document has been successfully uploaded」（警告なし）

## ファイル

| ファイル | 中身 |
| --- | --- |
| `syson_elements.json` | 4つのファイル（vehicle、satisfy_test、vertical_test、refinement_test）を取り込んだ後の全要素（164要素） |
