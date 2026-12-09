# run.py：data.ttl を shapes.ttl のルールで検証する
from pathlib import Path
from pyshacl import validate

here = Path(__file__).parent  # どこから実行しても、このフォルダのファイルを読む
ok, _, text = validate(str(here / "data.ttl"), shacl_graph=str(here / "shapes.ttl"))
print("適合:", ok)
print(text)
