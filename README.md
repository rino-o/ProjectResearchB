# プロジェクト研究B

要求と設計、抽象と具体の4モデル間の整合性を、ナレッジグラフ（KG）上の SHACL 制約で検査・修復する研究。
研究の記録は Notion（プロジェクト研究B → 研究ログ）に書く。

## フォルダ構成

| フォルダ | 役割 | 中身 |
| --- | --- | --- |
| `docs/` | 計画・メモ | `プロ研方向性.md`（研究計画書） |
| `models/` | 入力：SysML v2 モデル | `sysml_input/`（2021年3月→11月の修正の入力一式：部品ツリー・図・要求。今の検出の対象）、`vehicle/`（車両モデルの全体ファイル＋SysON 用に書き方を直したコピー。直した規則は `vehicle/README.md`）、`vehicle_b_other/`（`sysml_input/` にない vehicle_b の部品ツリー：2021年4月版など）、`test/`（テストモデル） |
| `sysml2kg/` | 変換：SysML v2 → JSON-LD → Neo4j | `fetch_sysml.py`、`load_neo4j.py`、`queries.cypher`、Neo4j の起動設定、`sample/` |
| `shacl/` | 検証：研究の本体（SHACL のルール） | `rules/`（ルール）、`tests/`（単体テスト）、`run_tests.py`、`check_kg.py`、`practice/`（練習用）。詳しくは `shacl/README.md` |
| `output/` | 生成物（Git 管理外） | `model.jsonld` など。スクリプトを動かすとできる |
| `results/` | 結果の証拠（Git 管理） | 作り直せない出力や検査レポートを `日付_内容/` ごとに README 付きで保存 |
| `tools/` | 外部ツールの設定 | `syson/docker-compose.yml`（SysON の起動設定） |
| `.venv/` | Python 環境（Git 管理外） | 下の「初回だけ」で作る |

## 初回だけ：Python 環境を作る（Windows / PowerShell）

```powershell
cd C:\ProjectResearchB
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## いつもの再開手順

VS Code で `C:\ProjectResearchB` を開き、ターミナルで:

```powershell
.venv\Scripts\activate
```

- SHACL 検証：`python shacl\practice\run.py`
- JSON → JSON-LD：`cd sysml2kg` → `python fetch_sysml.py --input sample\vehicle_api_response.json`
- JSON-LD → Neo4j：Docker Desktop を起動 → `cd sysml2kg` →
  `docker compose -f docker-compose.neo4j.yml up -d` → `python load_neo4j.py ..\output\model.jsonld --reset`
- Neo4j 画面：http://localhost:7474（neo4j / password123）

詳しくは `sysml2kg/README.md`。
