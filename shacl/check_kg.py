"""
本物の KG にルールを当て、報告を CSV と SHACL の検査レポート（Turtle）に書き出すスクリプト。

使い方の例:
  python shacl/check_kg.py --kg results/2026-12-18_kg_202103_202111/kg.ttl.gz \
    --rule shacl/rules/H1.ttl --rule shacl/rules/H2.ttl --out output/H1H2
  → output/H1H2/report.csv（1行 = 報告1件）と output/H1H2/report.ttl（pySHACL の検査レポート）
"""
import argparse
import csv
import gzip
import os

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF, RDFS

SH = Namespace("http://www.w3.org/ns/shacl#")
SYSML = Namespace("https://www.omg.org/spec/sysml/vocabulary#")
PRB = Namespace("https://github.com/rino-o/ProjectResearch/vocab#")


def load(path):
    g = Graph()
    if path.endswith(".gz"):
        g.parse(data=gzip.open(path).read().decode("utf-8"), format="turtle")
    else:
        g.parse(path, format="turtle")
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kg", required=True)
    ap.add_argument("--rule", action="append", required=True, help="ルールのファイル（何個でも）")
    ap.add_argument("--out", required=True, help="書き出すフォルダ")
    args = ap.parse_args()

    kg = load(args.kg)
    shapes = Graph()
    for r in args.rule:
        shapes.parse(r, format="turtle")
    conforms, report, _ = validate(kg, shacl_graph=shapes, advanced=True, inference="none")

    rows = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        focus = report.value(res, SH.focusNode)
        shape = report.value(res, SH.sourceShape)
        rows.append({
            "rule": str(shapes.value(shape, RDFS.label) or shape),
            "severity": str(report.value(res, SH.resultSeverity)).rsplit("#", 1)[-1],
            "model": str(kg.value(focus, PRB.inModel) or "").rsplit("#", 1)[-1],
            "name": str(kg.value(focus, SYSML.declaredName) or ""),
            "qualifiedName": str(kg.value(focus, SYSML.qualifiedName) or ""),
            "focus": str(focus),
            "message": str(report.value(res, SH.resultMessage) or ""),
        })
    rows.sort(key=lambda r: (r["rule"], r["qualifiedName"]))

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "report.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["rule", "severity", "model", "name", "qualifiedName", "focus", "message"])
        w.writeheader()
        w.writerows(rows)
    report.serialize(os.path.join(args.out, "report.ttl"), format="turtle")

    print(f"適合: {conforms}　報告: {len(rows)} 件")
    for r in rows:
        print(f"  {r['rule']:<14} {r['severity']:<9} {r['model']:<3} {r['name']}")
    print(f"saved : {args.out}/report.csv, report.ttl")


if __name__ == "__main__":
    main()
