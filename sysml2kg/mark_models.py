"""
4モデルの所属の印（prb:inModel）を TTL にするスクリプト。

モデルごとの入口を設定として受け取り、入口とその下にある要素のうち、
  - 部品の入口（--part-entry）からは部品の使用（PartUsage）だけ
  - 要求の入口（--req-entry）からは要求の使用（RequirementUsage）だけ
に印を付ける。入口そのものが部品の使用なら、それにも付ける（例：一番上の vehicle_b）。
ルールに検証の例の名前を書かずに済むよう、例に依存するのはこの入口の設定だけにする（2026/12/17 に決定）。

  <要素> prb:inModel prb:A1 .

入口の下にあっても種類が違うもの（例：3月版の要求の入れ物 vehicle_b_SpecificationContext と、
その中で上書きした vehicle_b はどちらも部品の使用で、要求の入口の下にある）には付けない。

使い方の例（検証の例：3月版 → 11月版）:
  python sysml2kg/mark_models.py \
    --input results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json \
    --input results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json \
    --part-entry "A1=VehicleModel::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" \
    --req-entry  "R1=VehicleModel::VehicleConfigurations::VehicleConfiguration_b::Requirements" \
    --part-entry "A2=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" \
    --req-entry  "R2=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::Requirements" \
    --out-ttl output/in_model.ttl --out-csv output/in_model.csv
"""
import argparse
import csv
import json
import os
import sys

BASE = "https://example.org/sysml/element/"            # fetch_sysml.py と同じ
PRB = "https://github.com/rino-o/ProjectResearch/vocab#"


def parse_entries(given, kind):
    out = []
    for s in given:
        if "=" not in s:
            sys.exit(f"入口の形が違います（'モデル名=qualifiedName'）：{s}")
        label, q = s.split("=", 1)
        out.append((label.strip(), kind, q.strip()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", action="append", required=True, help="モデルの JSON（SysON の API の応答。何個でも）")
    ap.add_argument("--part-entry", action="append", default=[], help="'モデル名=部品の入口の qualifiedName'")
    ap.add_argument("--req-entry", action="append", default=[], help="'モデル名=要求の入口の qualifiedName'")
    ap.add_argument("--out-ttl", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    entries = parse_entries(args.part_entry, "PartUsage") + parse_entries(args.req_entry, "RequirementUsage")
    if not entries:
        sys.exit("--part-entry か --req-entry を1つ以上指定してください")

    rows, found_entry = [], set()
    for path in args.input:
        with open(path, encoding="utf-8") as f:
            elements = json.load(f)
        for e in elements:
            q = e.get("qualifiedName") or ""
            for label, kind, entry in entries:
                if q == entry:
                    found_entry.add((label, entry))
                if e.get("@type") == kind and (q == entry or q.startswith(entry + "::")):
                    rows.append({"model": label, "kind": kind, "qualifiedName": q, "id": e["@id"]})

    missing = [(l, q) for l, _, q in entries if (l, q) not in found_entry]
    if missing:
        sys.exit(f"入口が見つかりません：{missing}")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        sys.exit("1つの要素に2つ以上の印が付きます。入口の設定を見直してください")

    for p in (args.out_ttl, args.out_csv):
        os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(args.out_ttl, "w", encoding="utf-8") as f:
        f.write(f"@prefix prb: <{PRB}> .\n\n")
        for r in rows:
            f.write(f"<{BASE}{r['id']}> prb:inModel prb:{r['model']} .\n")
    with open(args.out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "kind", "qualifiedName", "id"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: (r["model"], r["qualifiedName"])))

    count = {}
    for r in rows:
        count[(r["model"], r["kind"])] = count.get((r["model"], r["kind"]), 0) + 1
    for k in sorted(count):
        print(f"  {k[0]:<3} {k[1]:<17} {count[k]}")
    print(f"marks : {len(rows)} 個 → {args.out_ttl}")


if __name__ == "__main__":
    main()
