"""
いくつかのモデル（JSON-LD）と矢印（TTL）を、1つの KG（Turtle）にまとめるスクリプト。

使い方の例:
  python sysml2kg/build_kg.py \
    --jsonld output/vehicle20210322.jsonld --jsonld output/vehicle202111.jsonld \
    --ttl results/2026-12-17_unchanged_202103_202111/unchanged.ttl \
    --ttl results/2026-12-17_vertical_202103_202111/vertical.ttl \
    --out output/kg.ttl.gz

--out の名前が .gz で終わるときは gzip で縮めて書く。
"""
import argparse
import gzip
import os

from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF

PRB = Namespace("https://github.com/rino-o/ProjectResearch/vocab#")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jsonld", action="append", default=[], help="モデルの JSON-LD（何個でも）")
    ap.add_argument("--ttl", action="append", default=[], help="矢印の TTL（何個でも）")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    g = Graph()
    g.bind("prb", PRB)
    for path, fmt in [(p, "json-ld") for p in args.jsonld] + [(p, "turtle") for p in args.ttl]:
        before = len(g)
        g.parse(path, format=fmt)
        print(f"{len(g) - before:>8} トリプル ← {path}")
    print(f"{len(g):>8} トリプル（合計）")

    # 矢印の両端が KG の中の要素（型がある）かを確かめる
    for p in ("unchanged", "refines", "derives"):
        pairs = list(g.subject_objects(PRB[p]))
        dangling = [(s, o) for s, o in pairs
                    if (s, RDF.type, None) not in g or (o, RDF.type, None) not in g]
        print(f"prb:{p:<9} {len(pairs):>4} 本（端が見つからないもの {len(dangling)}）")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    data = g.serialize(format="turtle").encode("utf-8")
    if args.out.endswith(".gz"):
        with gzip.open(args.out, "wb") as f:
            f.write(data)
    else:
        with open(args.out, "wb") as f:
            f.write(data)
    print(f"saved : {args.out}")


if __name__ == "__main__":
    main()
