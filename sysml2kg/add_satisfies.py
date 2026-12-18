"""
満たす関係の上の層（prb:satisfies と prb:source）を TTL にするスクリプト。

SysML v2 の満たす関係（SatisfyRequirementUsage）は、KG の中では
  satisfy → 主語（SubjectMembership → ReferenceUsage）→ 値（FeatureValue）
          → 参照の式（FeatureReferenceExpression）→ 指している先（referent）
と遠回りになり、版によって道も違う。そこで元の JSON（並び順や featureTarget が残っている）から
満たす側の部品を読み、短い矢印にして上乗せする。元のデータ（下の層）はそのまま残す（2026/12/17 に決定）。

  <部品> prb:satisfies <要求> .

書き方（決定事項の「prb:source で元を指す」に合わせる）:
  上の層の矢印そのものに印を付けるため、RDF の「文についての文」（reification）を使う。
    _:s a rdf:Statement ; rdf:subject <部品> ; rdf:predicate prb:satisfies ; rdf:object <要求> ;
        prb:source <satisfy> .
  ルールは <部品> prb:satisfies <要求> だけを読めばよく、違反から元の satisfy に戻りたいときだけ
  rdf:Statement をたどる。

満たす側の部品の読み方:
  1. 指している先が鎖（vehicle_b.engine のような FeatureChaining）なら、たどり着く先（featureTarget）。
     JSON の chainingFeature の並びの最後と一致することも確かめる
  2. 指している先が、部品の入口（--part-entry）の下にない部品で、上書き（Redefinition）を持つなら、
     上書きの元を入口の下に着くまでたどる（3月版は、要求の入れ物の中で上書きした vehicle_b を指している）
  満たす先が要求の使用でないもの（例：11月版の Views の satisfy requirement sv）は上の層に入れない。

使い方の例:
  python sysml2kg/add_satisfies.py \
    --input results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json \
    --input results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json \
    --part-entry "VehicleModel::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" \
    --part-entry "sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" \
    --out-ttl output/satisfies.ttl --out-csv output/satisfies.csv
"""
import argparse
import csv
import json
import os
import sys

BASE = "https://example.org/sysml/element/"            # fetch_sysml.py と同じ
PRB = "https://github.com/rino-o/ProjectResearch/vocab#"


def ref(x):
    """{'@id': ...} か、その1要素のリストから ID を取り出す。"""
    if isinstance(x, list):
        x = x[0] if len(x) == 1 else None
    return x.get("@id") if isinstance(x, dict) else None


def owned(by, e, kind):
    return [by[r["@id"]] for r in (e.get("ownedRelationship") or [])
            if r["@id"] in by and by[r["@id"]].get("@type") == kind]


def under(q, entries):
    return any(q == p or q.startswith(p + "::") for p in entries)


def satisfier(by, s, entries, notes):
    """satisfy の満たす側の部品を返す。読めなければ None。"""
    sm = owned(by, s, "SubjectMembership")
    if len(sm) != 1:
        notes.append("主語（SubjectMembership）がちょうど1つではない")
        return None
    subj = by.get(ref(sm[0].get("ownedMemberElement")))
    fv = owned(by, subj, "FeatureValue") if subj else []
    expr = by.get(ref(fv[0].get("value"))) if len(fv) == 1 else None
    if not expr or expr.get("@type") != "FeatureReferenceExpression":
        notes.append("主語の値が参照の式（FeatureReferenceExpression）ではない")
        return None
    t = by.get(ref(expr.get("referent")))
    if t is None:
        notes.append("参照の式の指している先が見つからない")
        return None

    chain = t.get("chainingFeature") or []
    if chain:
        last = chain[-1]["@id"]
        target = ref(t.get("featureTarget"))
        if target and target != last:
            notes.append("鎖の featureTarget と並びの最後が一致しない")
            return None
        t = by[last]
        notes.append(f"鎖 {len(chain)} 段の最後")

    steps = 0
    while not under(t.get("qualifiedName") or "", entries):
        rd = owned(by, t, "Redefinition")
        nxt = by.get(ref(rd[0].get("redefinedFeature"))) if len(rd) == 1 else None
        if nxt is None:
            break
        t, steps = nxt, steps + 1
    if steps:
        notes.append(f"上書きの元を {steps} 歩たどった")
    if t.get("@type") != "PartUsage":
        notes.append(f"満たす側が部品の使用ではない（{t.get('@type')}）")
        return None
    if not under(t.get("qualifiedName") or "", entries):
        notes.append("満たす側が部品の入口の下にない（上の層には入れる）")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", action="append", required=True, help="モデルの JSON（何個でも）")
    ap.add_argument("--part-entry", action="append", default=[], help="部品の入口の qualifiedName（何個でも）")
    ap.add_argument("--out-ttl", required=True)
    ap.add_argument("--out-csv", required=True)
    args = ap.parse_args()

    rows, triples = [], []
    for path in args.input:
        with open(path, encoding="utf-8") as f:
            elements = json.load(f)
        by = {e["@id"]: e for e in elements}
        for s in elements:
            if s.get("@type") != "SatisfyRequirementUsage":
                continue
            notes = []
            r = by.get(ref(s.get("satisfiedRequirement")))
            p = None
            if r is None or r.get("@type") != "RequirementUsage":
                notes.append(f"満たす先が要求の使用ではない（{r.get('@type') if r else None}）。上の層に入れない")
            else:
                p = satisfier(by, s, args.part_entry, notes)
            ok = p is not None and r is not None and r.get("@type") == "RequirementUsage"
            rows.append({
                "status": "added" if ok else "skipped",
                "input": os.path.basename(path),
                "part": (p or {}).get("qualifiedName", "") if ok else "",
                "requirement": (r or {}).get("qualifiedName", "") if ok else "",
                "satisfy_id": s["@id"],
                "note": "；".join(notes),
            })
            if ok:
                triples.append((p["@id"], r["@id"], s["@id"]))

    for path in (args.out_ttl, args.out_csv):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(args.out_ttl, "w", encoding="utf-8") as f:
        f.write(f"@prefix prb: <{PRB}> .\n")
        f.write("@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n\n")
        for p, r, s in triples:
            f.write(f"<{BASE}{p}> prb:satisfies <{BASE}{r}> .\n")
            f.write(f"[] a rdf:Statement ; rdf:subject <{BASE}{p}> ; rdf:predicate prb:satisfies ;\n"
                    f"   rdf:object <{BASE}{r}> ; prb:source <{BASE}{s}> .\n\n")
    with open(args.out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["status"])
        w.writeheader()
        w.writerows(rows)

    for row in rows:
        short = lambda q: q.split("::")[-1]
        print(f"  {row['status']:<7} {row['input'][:28]:<28} "
              f"{short(row['part']):<14} → {short(row['requirement']):<32} {row['note']}")
    print(f"satisfies : {len(triples)} 本 → {args.out_ttl}")


if __name__ == "__main__":
    main()
