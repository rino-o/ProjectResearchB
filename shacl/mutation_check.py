"""
単体テストが効いているか（ルールの書き間違いに気づけるか）を確かめるスクリプト。

ルールをわざと書き間違えた版（矢印の種類を1つ外す、印の条件をゆるめる、一番下／まとめの条件を外す、
まとめ経由のたどり方をやめる）を自動で作り、そのルールの単体テストに当てる。
どの書き間違いでも、どれかの例が不一致（NG）になれば、テストはその条件を確かめられている。
MC/DC（条件1つごとに、その条件だけで結果が変わる例を用意する）で例を選んだことの確認に使う。

使い方:
  python shacl/mutation_check.py H1 H2 X1 V1 V2 V3 V4
"""
import os, re, subprocess, sys, tempfile
MUT = os.path.join(tempfile.gettempdir(), "prb_mutation.ttl")
def run(rule, text):
    open(MUT,"w").write(text)
    out=subprocess.run(["python3","shacl/run_tests.py",rule,"--rule-file",MUT],capture_output=True,text=True).stdout
    return [l.split()[1] for l in out.splitlines() if l.strip().startswith("NG")]
def muts(s):
    m=[]
    # 矢印の種類を1つずつ外す（その SPARQL の中のすべての出現）
    for alt in ["prb:unchanged|prb:refines|prb:derives","prb:unchanged|prb:refines"]:
        if alt in s:
            kinds=alt.split("|")
            for k in kinds:
                m.append((f"{alt} から {k} を外す", s.replace(alt,"|".join(x for x in kinds if x!=k))))
    # 印の条件を1行ずつ外す
    for line in sorted(set(re.findall(r".*prb:inModel prb:[RA][12] [.;]\n", s))):
        for i in [mm.start() for mm in re.finditer(re.escape(line), s)]:
            t=s[:i]+line.replace(re.search(r"prb:inModel prb:[RA][12]",line).group(0),"prb:inModel ?anyModel"+str(i))+s[i+len(line):]
            m.append((f"印の条件をゆるめる：{line.strip()}（{i}文字目）", t))
    # まとめ・一番下の条件を外す
    for blk in re.findall(r"            FILTER (?:NOT )?EXISTS \{\n                \?child.*?\n            \}\n", s, re.S):
        for i in [mm.start() for mm in re.finditer(re.escape(blk), s)]:
            m.append((f"一番下／まとめの条件を外す（{i}文字目）", s[:i]+s[i+len(blk):]))
    # まとめ経由（owningType*）を自分だけにする
    for mm in re.finditer(r"(\$this|\?r) sysml:owningType\* (\?req\d?) \.", s):
        m.append((f"owningType* を自分だけにする（{mm.start()}文字目）", s[:mm.start()]+f"BIND({mm.group(1)} AS {mm.group(2)})"+s[mm.end():]))
    for mm in re.finditer(r"(\?r prb:inModel prb:R1 ;\n\s*)sysml:owningType\* (\?req1) \.", s):
        m.append((f"3月版の側の owningType* を自分だけにする（{mm.start()}文字目）", s[:mm.start()]+mm.group(1).replace(";",".")+f"BIND(?r AS {mm.group(2)})"+s[mm.end():]))
    return m
for rule in sys.argv[1:]:
    s=open(f"shacl/rules/{rule}.ttl").read(); ms=muts(s); missed=0
    for name,t in ms:
        if t==s: continue
        ng=run(rule,t)
        if not ng: missed+=1
        print(f"  {rule} {'検出' if ng else '★見逃し'}：{name} → {','.join(ng) if ng else ''}")
    print(f"{rule}：書き間違い {len(ms)} 通り中、見逃し {missed}")
