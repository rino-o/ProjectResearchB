"""
同じ関係（prb:unchanged）を自動で付けるスクリプト。

抽象のモデルと具体のモデル（どちらも SysON の標準 API の応答 JSON）を読み、
見る範囲（--part-scope・--req-scope）の中の部品・要求について、次の2つがどちらも同じものを
「同じ」と見なして結ぶ（基準②、2026/12/17 に決定）。

  1. 名前の道：見る範囲の一番上より下の、親子の名前を順につないだもの
     （例：範囲が vehicle_b なら rearAxleAssembly::rearAxle）
  2. 型：その要素の型（part def や requirement def）の名前の集まり

矢印の向きは、詳細化関係（具体 to 抽象）にそろえて「具体 → 抽象」にする。
  <具体の要素> prb:unchanged <抽象の要素> .

結ばれなかった要素（片方にしかない・型が違う）は CSV に残し、
詳細化関係・導出関係の候補の表を作るときに使う。

使い方の例（検証の例：3月版 → 11月版）:
  python sysml2kg/link_unchanged.py \
    --abstract results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json \
    --concrete results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json \
    --part-scope "VehicleModel::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" \
    --req-scope "VehicleModel::VehicleConfigurations::VehicleConfiguration_b::Requirements::vehicle_b_SpecificationContext=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::Requirements" \
    --out-ttl output/unchanged.ttl --out-csv output/unchanged.csv
"""
import argparse
import csv
import json
import os
import sys

BASE = "https://example.org/sysml/element/"            # fetch_sysml.py と同じ
PRB = "https://github.com/rino-o/ProjectResearch/vocab#"
TYPES = ("PartUsage", "RequirementUsage")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def collect(elements, scopes):
    """見る範囲の中の部品・要求を {(種類, 範囲の番号, 名前の道): (要素, 型の名前)} にする。

    scopes は [(種類, qualifiedName), ...]。種類は PartUsage か RequirementUsage。
    名前の道は、範囲の一番上より下の名前をつないだもの。一番上の要素そのものは "." とする。
    （一番上の名前は版ごとに違ってよい。例：3月版の vehicle_b_SpecificationContext と
    11月版の Requirements）
    """
    by_id = {e["@id"]: e for e in elements}
    out = {}
    for e in elements:
        kind = e.get("@type")
        q = e.get("qualifiedName") or ""
        for i, (k, p) in enumerate(scopes):
            if kind == k and (q == p or q.startswith(p + "::")):
                path = q[len(p):].lstrip(":") or "."
                types = tuple(sorted(
                    (by_id.get(t["@id"], {}).get("declaredName") or "")
                    for t in (e.get("type") or [])
                ))
                out[(k, i, path)] = (e, types)
                break
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--abstract", required=True, help="抽象のモデルの JSON")
    ap.add_argument("--concrete", required=True, help="具体のモデルの JSON")
    ap.add_argument("--part-scope", action="append", default=[],
                    help="部品を見る範囲。'抽象の qualifiedName=具体の qualifiedName'。何個でも指定できる")
    ap.add_argument("--req-scope", action="append", default=[],
                    help="要求を見る範囲。形は --part-scope と同じ")
    ap.add_argument("--out-ttl", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    pairs = []
    for kind, given in (("PartUsage", args.part_scope), ("RequirementUsage", args.req_scope)):
        for s in given:
            if "=" not in s:
                sys.exit(f"範囲の形が違います：{s}")
            a, c = s.split("=", 1)
            pairs.append((kind, a.strip(), c.strip()))
    if not pairs:
        sys.exit("--part-scope か --req-scope を1つ以上指定してください")

    A = collect(load(args.abstract), [(k, a) for k, a, _ in pairs])
    C = collect(load(args.concrete), [(k, c) for k, _, c in pairs])

    rows, links = [], []
    for key in sorted(set(A) | set(C)):
        a, c = A.get(key), C.get(key)
        kind = key[0]
        if a and c and a[1] == c[1]:
            status = "same"
            links.append((c[0]["@id"], a[0]["@id"]))
        elif a and c:
            status = "type_differs"
        elif a:
            status = "only_abstract"
        else:
            status = "only_concrete"
        rows.append({
            "status": status,
            "kind": kind,
            "path": key[2],
            "abstract_type": "|".join(a[1]) if a else "",
            "concrete_type": "|".join(c[1]) if c else "",
            "abstract_id": a[0]["@id"] if a else "",
            "concrete_id": c[0]["@id"] if c else "",
        })

    for p in (args.out_ttl, args.out_csv):
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(args.out_ttl, "w", encoding="utf-8") as f:
        f.write(f"@prefix prb: <{PRB}> .\n\n")
        for c_id, a_id in links:
            f.write(f"<{BASE}{c_id}> prb:unchanged <{BASE}{a_id}> .\n")
    with open(args.out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["status"])
        w.writeheader()
        w.writerows(rows)

    count = {}
    for r in rows:
        count[(r["kind"], r["status"])] = count.get((r["kind"], r["status"]), 0) + 1
    print(f"abstract : {len(A)} 個（部品・要求）")
    print(f"concrete : {len(C)} 個（部品・要求）")
    for k in sorted(count):
        print(f"  {k[0]:<17} {k[1]:<14} {count[k]}")
    print(f"links    : {len(links)} 本 → {args.out_ttl}")
    print(f"list     : {args.out_csv}")


if __name__ == "__main__":
    main()
