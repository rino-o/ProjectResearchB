"""
人が決めた垂直の関係（詳細化関係・導出関係）を TTL にするスクリプト。

決めた矢印を CSV に書き、抽象と具体のモデル（SysON の API の JSON）と一緒に渡すと、
qualifiedName から要素の ID を探して TTL に書き出す。

CSV の列:
  relation   : refines（詳細化関係）か derives（導出関係）
  concrete   : 具体の要素の qualifiedName
  abstract   : 抽象の要素の qualifiedName
  note       : 決めた理由など（TTL には書かない）

矢印の向きは「具体 → 抽象」（prb:unchanged と同じ）。
  <具体の要素> prb:refines <抽象の要素> .
  <具体の要素> prb:derives <抽象の要素> .   （具体の要求は抽象の要求から導出された）

使い方の例:
  python sysml2kg/add_vertical.py --abstract 抽象.json --concrete 具体.json \
    --decisions 決めた矢印.csv --out-ttl output/vertical.ttl
"""
import argparse
import csv
import json
import os
import sys

BASE = "https://example.org/sysml/element/"            # fetch_sysml.py と同じ
PRB = "https://github.com/rino-o/ProjectResearch/vocab#"
RELATIONS = {"refines", "derives"}


def index(path):
    with open(path, encoding="utf-8") as f:
        elements = json.load(f)
    out = {}
    for e in elements:
        q = e.get("qualifiedName")
        if q and e.get("@type") in ("PartUsage", "RequirementUsage"):
            out.setdefault(q, []).append(e)
    return out


def find(idx, q, side):
    hits = idx.get(q, [])
    if len(hits) != 1:
        sys.exit(f"{side} の要素がちょうど1つ見つかりません（{len(hits)} 個）：{q}")
    return hits[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abstract", required=True)
    ap.add_argument("--concrete", required=True)
    ap.add_argument("--decisions", required=True, help="決めた矢印の CSV")
    ap.add_argument("--out-ttl", required=True)
    args = ap.parse_args()

    A, C = index(args.abstract), index(args.concrete)
    lines = []
    with open(args.decisions, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            rel = row["relation"].strip()
            if rel not in RELATIONS:
                sys.exit(f"relation は {sorted(RELATIONS)} のどれか：{rel}")
            c = find(C, row["concrete"].strip(), "具体")
            a = find(A, row["abstract"].strip(), "抽象")
            if rel == "derives" and not (a["@type"] == c["@type"] == "RequirementUsage"):
                sys.exit(f"導出関係は要求どうしにしか使えません：{row['concrete']}")
            lines.append(f"<{BASE}{c['@id']}> prb:{rel} <{BASE}{a['@id']}> .")

    os.makedirs(os.path.dirname(os.path.abspath(args.out_ttl)), exist_ok=True)
    with open(args.out_ttl, "w", encoding="utf-8") as f:
        f.write(f"@prefix prb: <{PRB}> .\n\n")
        f.write("\n".join(lines) + "\n")
    print(f"links : {len(lines)} 本 → {args.out_ttl}")


if __name__ == "__main__":
    main()
