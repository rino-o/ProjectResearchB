"""
ルールの単体テストを動かし、期待する結果（expected.csv）と自動で比べるスクリプト。

置き場所（2026/12/18 に決定）:
  shacl/rules/<ルール名>.ttl          ルール
  shacl/tests/<ルール名>/*.ttl        小さな KG（1ファイル = 1つの例）
  shacl/tests/<ルール名>/expected.csv 期待する結果。列は test, example, rule, focus, severity
                                      （X1 のように報告に部品も付くルールは value の列も足す）
                                      1行 = 出てほしい報告1件。報告なしの例は focus を空にした1行

小さな KG ごとに、そのフォルダのルールだけを当て、報告（どの要素が・どの重さで）を集めて比べる。
要素は IRI の # の後ろ（ex:r2 なら r2）で比べる。

使い方:
  python shacl/run_tests.py            すべてのルール
  python shacl/run_tests.py H1         指定したルールだけ
  python shacl/run_tests.py H2 --rule-file shacl/rules/strict/H2_strict.ttl
                                       別のルールのファイルを、そのルールのテストに当てる（見比べ用）
すべて一致すれば終了コード 0、1つでも違えば 1。
"""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from pyshacl import validate
from rdflib import Graph, Namespace
from rdflib.namespace import RDF

SH = Namespace("http://www.w3.org/ns/shacl#")
HERE = Path(__file__).parent


def local(iri):
    s = str(iri)
    return s.rsplit("#", 1)[-1] if "#" in s else s.rsplit("/", 1)[-1]


def reports(data_path, shapes, with_value):
    data = Graph().parse(data_path, format="turtle")
    _, report, _ = validate(data, shacl_graph=shapes, advanced=True, inference="none")
    out = Counter()
    for r in report.subjects(RDF.type, SH.ValidationResult):
        key = (local(report.value(r, SH.focusNode)),)
        if with_value:
            key += (local(report.value(r, SH.value) or ""),)
        out[key + (local(report.value(r, SH.resultSeverity)),)] += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rules", nargs="*", help="ルール名（省略するとすべて）")
    ap.add_argument("--rule-file", help="ルールのファイルを差し替える（ルール名を1つだけ指定したとき）")
    args = ap.parse_args()

    names = args.rules or sorted(p.name for p in (HERE / "tests").iterdir() if p.is_dir())
    if args.rule_file and len(names) != 1:
        sys.exit("--rule-file はルール名を1つだけ指定したときに使えます")

    failed = 0
    for name in names:
        rule_path = Path(args.rule_file) if args.rule_file else HERE / "rules" / f"{name}.ttl"
        shapes = Graph().parse(rule_path, format="turtle")
        expected, label = {}, {}
        with open(HERE / "tests" / name / "expected.csv", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            with_value = "value" in (reader.fieldnames or [])
            for row in reader:
                expected.setdefault(row["test"], Counter())
                label[row["test"]] = row["example"]
                if row["focus"]:
                    key = (row["focus"],) + ((row["value"],) if with_value else ())
                    expected[row["test"]][key + (row["severity"],)] += 1
        print(f"== {name}（ルール：{rule_path}）")
        for test in sorted(expected):
            got = reports(HERE / "tests" / name / f"{test}.ttl", shapes, with_value)
            ok = got == expected[test]
            failed += not ok
            show = lambda c: "、".join(f"{k[-1]} " + "・".join(k[:-1]) + (f"×{v}" if v > 1 else "")
                                      for k, v in sorted(c.items())) or "報告なし"
            print(f"  {'OK  ' if ok else 'NG  '}{test:<22} {label[test]:<12} 期待：{show(expected[test])}"
                  + ("" if ok else f" ／ 実際：{show(got)}"))
    print(f"\n結果：{'すべて一致' if not failed else f'{failed} 個の例が一致しない'}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
