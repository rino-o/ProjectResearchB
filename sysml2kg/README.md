# SysML v2 → JSON-LD → Neo4j ナレッジグラフ

SysML v2 API の応答（JSON）を JSON-LD に変換し、Neo4j でナレッジグラフにします。

```
APIの応答JSON（サンプル or 本物のAPIサーバー）
   --fetch_sysml.py-->  ../output/model.jsonld（JSON-LD）
   --load_neo4j.py-->   Neo4j（ナレッジグラフ）
```

## フォルダの中身
| ファイル | 役割 |
|---|---|
| `sample/vehicle_api_response.json` | SysML v2 API が返すのと同じ形のサンプル（`sample/vehicle.sysml` の車両モデル相当） |
| `fetch_sysml.py` | APIの応答 → JSON-LD に変換（ファイルからでもAPIサーバーからでも可） |
| `vocab/SysML-vocab.ttl` | SysML v2 の公式の語彙。`fetch_sysml.py` が項目名の住所を決めるのに使う |
| `load_neo4j.py` | JSON-LD → Neo4j に取り込み |
| `docker-compose.neo4j.yml` | Neo4j（n10s プラグイン付き）の起動設定 |
| `queries.cypher` | Neo4j で試す検索クエリ集 |

## 手順（Windows / PowerShell）

### 1. Neo4j を起動
Docker Desktop を起動しておき（左下が「Engine running」）、このフォルダで:
```powershell
docker compose -f docker-compose.neo4j.yml up -d
```
1〜2分待って http://localhost:7474 を開き、ユーザー `neo4j` / パスワード `password123` でログイン。

### 2. Python の準備
Python 環境（`.venv`）はリポジトリの一番上（`C:\ProjectResearchB`）にあります。作り方は一番上の `README.md` を参照。
```powershell
C:\ProjectResearchB\.venv\Scripts\activate
cd C:\ProjectResearchB\sysml2kg
```
※「スクリプトの実行が無効」と出たら、先に `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` を実行。

### 3. JSON → JSON-LD
```powershell
python fetch_sysml.py --input sample\vehicle_api_response.json
```
`..\output\model.jsonld` ができます（生成物なので Git には入れません）。

### 4. JSON-LD → Neo4j
```powershell
python load_neo4j.py ..\output\model.jsonld --reset
```

### 5. グラフを見る
http://localhost:7474 で `queries.cypher` のクエリを貼って実行（Ctrl+Enter）。

## 本物の API サーバーにつなぐ場合
SysML v2 API サーバー（例: http://localhost:9000）にモデルが登録済みなら、手順3を次に置き換えるだけです。
```powershell
python fetch_sysml.py --api http://localhost:9000 --project-name Vehicle
```

## メモ
- 項目名・型の名前は、公式の語彙（`vocab/SysML-vocab.ttl`）にあれば公式の住所 `https://www.omg.org/spec/sysml/vocabulary#`、なければ仮の住所 `https://www.omg.org/spec/SysML/vocab#` になる。どの名前が仮の住所になったかは実行時に `names` の行に出る（2026/12/16）。
- 要素 IRI は `https://example.org/sysml/element/<UUID>`。変える場合は `fetch_sysml.py` の `BASE` を編集。
- `ScalarValues::Real` などの標準ライブラリ要素は API の応答に含まれないため、名前のない参照先ノードとして残ります。
- サンプルを作り直すときは `python sample\make_sample.py`。

## link_unchanged.py（2026/12/17）

抽象と具体のモデル（SysON の API の JSON）を読み、見る範囲の中の部品・要求で「名前の道と型が同じ」ものを `prb:unchanged`（具体 → 抽象）で結ぶ。結果は TTL（矢印）と CSV（全要素の一覧。結ばれなかったものも入る）。使い方はファイルの先頭と `results/2026-12-17_unchanged_202103_202111/README.md` にある。

## add_vertical.py（2026/12/17）

人が決めた詳細化関係・導出関係を CSV に書いて渡すと、qualifiedName から要素を探して `prb:refines`・`prb:derives`（具体 → 抽象）の TTL にする。例：`results/2026-12-17_vertical_202103_202111/`。

## build_kg.py（2026/12/17）

モデルの JSON-LD と矢印の TTL を1つの KG（Turtle、`.gz` なら縮める）にまとめ、矢印の両端が KG の中にあるかを確かめる。例：`results/2026-12-17_kg_202103_202111/`。

## mark_models.py（2026/12/18）

モデルごとの入口（`--part-entry`・`--req-entry` に `モデル名=qualifiedName`）を受け取り、入口の下の部品の使用・要求の使用に所属の印 `prb:inModel`（`prb:R1`・`prb:A1`・`prb:R2`・`prb:A2`）を付ける TTL を作る。部品の入口からは部品の使用だけ、要求の入口からは要求の使用だけに付ける。例：`results/2026-12-18_kg_202103_202111/`。

## add_satisfies.py（2026/12/18）

満たす関係（`SatisfyRequirementUsage`）を元の JSON から読み、上の層の短い矢印 `prb:satisfies`（部品 → 要求）と、どの satisfy から作ったかを指す `prb:source`（`rdf:Statement` に付ける）の TTL を作る。鎖（`vehicle_b.engine`）はたどり着く先、上書きした部品は上書きの元へたどる。例：`results/2026-12-18_kg_202103_202111/`。
