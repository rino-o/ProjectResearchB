#!/usr/bin/env python3
"""
SysML v2 API (パイロット実装) からモデル要素を取得し、JSON-LD ファイルとして保存する。

使い方:
    python fetch_sysml.py --input sample/vehicle_api_response.json   # サーバーなし（ファイルから）
    python fetch_sysml.py                          # 最初のプロジェクトの最新コミットを取得
    python fetch_sysml.py --project-name Vehicle   # プロジェクト名で指定
    python fetch_sysml.py --api http://localhost:9000   # 出力は ../output/model.jsonld
"""
import argparse
import os
import json
import sys

import requests

# 項目名・型の名前の住所。公式の語彙（vocab/SysML-vocab.ttl）にある名前は公式の住所、
# ない名前は仮の住所にする（決定事項「⓪ SysML v2 のモデルを KG にする」）
VOCAB = "https://www.omg.org/spec/sysml/vocabulary#"   # 公式の住所
TEMP_VOCAB = "https://www.omg.org/spec/SysML/vocab#"   # 仮の住所（公式の語彙にない名前だけ）
VOCAB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vocab", "SysML-vocab.ttl")
BASE = "https://example.org/sysml/element/"        # 要素IRIの接頭辞（UUIDの前に付く）


def get_json(url, params=None):
    r = requests.get(url, params=params,
                     headers={"Accept": "application/ld+json, application/json"},
                     timeout=60)
    r.raise_for_status()
    return r


def get_all_pages(url, page_size=1000):
    """page[size] と Link: rel="next" をたどって全件取得する"""
    items, params = [], {"page[size]": page_size}
    while url:
        r = get_json(url, params)
        data = r.json()
        items.extend(data if isinstance(data, list) else [data])
        url = r.links.get("next", {}).get("url")
        params = None  # next の URL にパラメータが含まれている
    return items


def pick_project(api, name):
    projects = get_all_pages(f"{api}/projects")
    if not projects:
        sys.exit("プロジェクトがありません。先に Jupyter で %publish してください。")
    if name:
        hits = [p for p in projects if p.get("name") == name]
        if not hits:
            names = ", ".join(str(p.get("name")) for p in projects)
            sys.exit(f"'{name}' が見つかりません。既存プロジェクト: {names}")
        # 同名が複数あるときは最後（たいてい最新）
        return hits[-1]
    return projects[-1]


def latest_commit_id(api, project):
    pid = project["@id"]
    # 既定ブランチの head を優先
    branch_ref = project.get("defaultBranch")
    if branch_ref and branch_ref.get("@id"):
        branch = get_json(f"{api}/projects/{pid}/branches/{branch_ref['@id']}").json()
        head = branch.get("head")
        if head and head.get("@id"):
            return head["@id"]
    commits = get_all_pages(f"{api}/projects/{pid}/commits")
    if not commits:
        sys.exit("このプロジェクトにはコミットがありません。")
    return commits[-1]["@id"]


def clean(value):
    """null や空配列を除去（JSON-LD 的には無視されるが、ファイルを軽くするため）"""
    if isinstance(value, dict):
        return {k: clean(v) for k, v in value.items() if v is not None and v != []}
    if isinstance(value, list):
        return [clean(v) for v in value if v is not None]
    return value


def official_names():
    """公式の語彙ファイルにある名前（# の後ろ）の集合"""
    from rdflib import Graph
    g = Graph()
    g.parse(VOCAB_FILE, format="turtle")
    return {str(s)[len(VOCAB):] for s in g.subjects() if str(s).startswith(VOCAB)}


def to_jsonld(elements, project, commit_id):
    graph = []
    used = set()  # 出てきた項目名と型の名前
    for e in elements:
        e = clean(e)
        e.pop("@context", None)  # サーバー側 context は使わず、下の共通 context に統一
        used.update(k for k in e if not k.startswith("@"))
        if isinstance(e.get("@type"), str):
            used.add(e["@type"])
        graph.append(e)
    official = official_names()
    unofficial = sorted(used - official)
    print(f"names  : {len(used)}（公式の語彙にない名前 {len(unofficial)}: {', '.join(unofficial) or 'なし'}）")
    context = {
        "@vocab": VOCAB,
        "@base": BASE,
        # {"@id": "..."} の参照は JSON-LD ではそのままノード間リンクになる
    }
    for name in unofficial:
        context[name] = TEMP_VOCAB + name
    return {"@context": context, "@graph": graph}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:9000")
    ap.add_argument("--project-name")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output", "model.jsonld"))
    ap.add_argument("--input", help="APIサーバーの代わりに、APIの応答JSONファイルを読む")
    a = ap.parse_args()

    if a.input:
        with open(a.input, encoding="utf-8") as f:
            elements = json.load(f)
        project, cid = {"@id": "local-file", "name": a.input}, "local-file"
        print(f"input  : {a.input}")
        print(f"elements: {len(elements)}")
        save(a.out, to_jsonld(elements, project, cid), project, cid)
        return

    project = pick_project(a.api, a.project_name)
    cid = latest_commit_id(a.api, project)
    print(f"project: {project.get('name')} ({project['@id']})")
    print(f"commit : {cid}")

    elements = get_all_pages(f"{a.api}/projects/{project['@id']}/commits/{cid}/elements")
    print(f"elements: {len(elements)}")

    save(a.out, to_jsonld(elements, project, cid), project, cid)


def save(out, doc, project, cid):
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    # 取得元の記録（ロード時にNeo4jへ書き込む）
    with open(out + ".meta.json", "w", encoding="utf-8") as f:
        json.dump({"projectId": project["@id"], "projectName": project.get("name"),
                   "commitId": cid}, f, ensure_ascii=False, indent=1)
    print(f"saved  : {out}")


if __name__ == "__main__":
    main()
