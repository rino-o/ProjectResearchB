#!/usr/bin/env python3
"""
JSON-LD ファイルを Neo4j に取り込む（neosemantics = n10s プラグインを使用）。

使い方:
    python load_neo4j.py ../output/model.jsonld
    python load_neo4j.py ../output/model.jsonld --reset      # 既存データを消してから取り込む

取り込み後のグラフ:
    - ノード: :Resource ＋ SysML の型名ラベル（:PartDefinition, :PartUsage など）
    - プロパティ: name, declaredName, elementId などのリテラル値
    - リレーション: owner, ownedRelationship, type など、参照プロパティ名そのまま
"""
import argparse
import json
import os

from neo4j import GraphDatabase


def run(session, q, **params):
    return list(session.run(q, **params))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonld")
    ap.add_argument("--uri", default=os.getenv("NEO4J_URI", "bolt://localhost:7687"))
    ap.add_argument("--user", default=os.getenv("NEO4J_USER", "neo4j"))
    ap.add_argument("--password", default=os.getenv("NEO4J_PASSWORD", "password123"))
    ap.add_argument("--reset", action="store_true")
    a = ap.parse_args()

    payload = open(a.jsonld, encoding="utf-8").read()
    meta_path = a.jsonld + ".meta.json"
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}

    driver = GraphDatabase.driver(a.uri, auth=(a.user, a.password))
    with driver.session() as s:
        if a.reset:
            # 設定ノード(_GraphConfig)も含めて全部消し、設定を作り直す
            run(s, "MATCH (n) DETACH DELETE n")

        # n10s の初期設定（初回のみ）
        run(s, "CREATE CONSTRAINT n10s_unique_uri IF NOT EXISTS "
               "FOR (r:Resource) REQUIRE r.uri IS UNIQUE")
        if not run(s, "MATCH (c:_GraphConfig) RETURN c LIMIT 1"):
            run(s, """CALL n10s.graphconfig.init({
                        handleVocabUris: 'IGNORE',   // 名前空間を外して短い名前にする
                        handleMultival: 'OVERWRITE', // 値は配列にせず単一値で保持
                        handleRDFTypes: 'LABELS'     // @type をラベルにする
                      })""")

        res = run(s, "CALL n10s.rdf.import.inline($p, 'JSON-LD')", p=payload)
        r = res[0]
        print(f"status={r['terminationStatus']} triples={r['triplesLoaded']} "
              f"parsed={r['triplesParsed']}")
        if r.get("extraInfo"):
            print("info:", r["extraInfo"])

        # 便利なインデックスと、取得元メタデータ
        run(s, "CREATE INDEX resource_name IF NOT EXISTS FOR (r:Resource) ON (r.name)")
        if meta:
            run(s, """MERGE (m:ModelSource {commitId: $commitId})
                      SET m.projectId = $projectId, m.projectName = $projectName,
                          m.loadedAt = datetime()""", **meta)

        # 件数サマリ
        print("\n上位ラベル:")
        for row in run(s, """MATCH (n:Resource) UNWIND labels(n) AS l
                             WITH l WHERE l <> 'Resource'
                             RETURN l, count(*) AS c ORDER BY c DESC LIMIT 15"""):
            print(f"  {row['l']:<28}{row['c']}")
    driver.close()


if __name__ == "__main__":
    main()
