"""
パイロット実装の API サーバー（localhost:9000）にある全プロジェクトについて、
最新のコミットの要素を JSON-LD で取り出し、output/ に保存する。

使い方（C:\\ProjectResearchB で .venv を有効にしてから）:
    python tools\\pilot_local\\save_elements.py

保存先: output/pilot_elements_<プロジェクト名の先頭の語>.json
（例: "SatisfyTest Wed Dec 09 ..." → output/pilot_elements_SatisfyTest.json）
同じ名前のプロジェクトが複数あるときは、一番新しく作られたものを使う。
"""
import json
import os

import requests

API = "http://localhost:9000"
HEADERS = {"Accept": "application/ld+json"}  # JSON-LD（@context 付き）で返してもらう
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "output")


def get(url, params=None):
    r = requests.get(url, headers=HEADERS, params=params, timeout=600)
    r.raise_for_status()
    return r.json()


def main():
    projects = get(f"{API}/projects", {"page[size]": 1000})
    groups = {}
    for p in projects:
        key = (p.get("name") or "").split(" ")[0]
        groups.setdefault(key, []).append(p)
    latest = {k: sorted(v, key=lambda p: p.get("created") or "", reverse=True) for k, v in groups.items()}

    print(f"プロジェクト: {', '.join(sorted(latest))}", flush=True)
    for key, candidates in sorted(latest.items()):
        print(f"{key}: 取り出し中（初回は数分かかることがある）...", flush=True)
        pid = cid = elements = None
        try:
            # 中身（コミット）のあるプロジェクトのうち、一番新しいものを使う
            for p in candidates:
                commits = get(f"{API}/projects/{p['@id']}/commits", {"page[size]": 1000})
                if commits:
                    commits.sort(key=lambda c: c.get("created") or "")
                    pid, cid = p["@id"], commits[-1]["@id"]
                    break
                print(f"{key}: 中身が空のプロジェクトを飛ばした（{p['@id']}）", flush=True)
            if pid is None:
                print(f"{key}: 中身のあるプロジェクトがない。Jupyter で %publish し直す", flush=True)
                continue
            elements = get(f"{API}/projects/{pid}/commits/{cid}/elements", {"page[size]": 1000})
        except requests.RequestException as e:
            print(f"{key}: 失敗（{type(e).__name__}）。API サーバーが動いているか確認して、もう一度実行する", flush=True)
            continue
        out = os.path.join(OUT_DIR, f"pilot_elements_{key}.json")
        with open(out, "w", encoding="utf-8") as f:
            json.dump(elements, f, ensure_ascii=False)
        print(f"{key:15} project={pid} commit={cid} elements={len(elements):4} -> {os.path.normpath(out)}", flush=True)


if __name__ == "__main__":
    main()
