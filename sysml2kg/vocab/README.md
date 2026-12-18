# vocab（SysML v2 の公式の語彙）

| ファイル | 中身 |
| --- | --- |
| `SysML-vocab.ttl` | SysML v2 の公式の語彙（項目名・型の名前 543個。住所は `https://www.omg.org/spec/sysml/vocabulary#`）。2026/12/16 に GitHub の `Systems-Modeling/SysML-v2-API-Services`（`public/oslc/SysML-vocab.ttl`）から取った。`oslc-op/oslc-specs` の `specs/sysml/SysML-vocab.ttl` と中身は同じ |

`fetch_sysml.py` はこのファイルを読み、ここにある名前は公式の住所、ない名前は仮の住所（`https://www.omg.org/spec/SysML/vocab#`）にする。
2026/12/16 時点で、SysON の出力に出てきて公式の語彙にない名前は `isNonunique` だけだった（3月版・2022年版の JSON で確かめた）。
