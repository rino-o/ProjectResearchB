# APIサーバーの応答（GET .../elements）と同じ形のサンプルを生成
import json, uuid
NS = uuid.UUID("12345678-1234-5678-1234-567812345678")
def uid(k): return str(uuid.uuid5(NS, k))
def ref(k): return {"@id": uid(k)}
REAL = {"@id": str(uuid.uuid5(NS, "lib:ScalarValues::Real"))}  # 標準ライブラリ（API外）
els = {}
def el(key, typ, name=None, owner=None, **kw):
    e = {"@id": uid(key), "@type": typ, "elementId": uid(key)}
    if name: e.update(name=name, declaredName=name)
    if owner: e.update(owner=ref(owner))
    if owner and not key.startswith(("m:","t:")): e["owningNamespace"]=ref(owner)
    e.update(kw); els[key] = e; return e
def member(owner, child, kind="OwningMembership"):
    m = el(f"m:{owner}/{child}", kind, owner=owner,
           membershipOwningNamespace=ref(owner), memberElement=ref(child),
           ownedRelatedElement=[ref(child)], owningRelatedElement=ref(owner),
           source=[ref(owner)], target=[ref(child)])
    els[owner].setdefault("ownedRelationship", []).append(ref(m_key := f"m:{owner}/{child}"))
    els[owner].setdefault("ownedMember", []).append(ref(child))
    if kind == "FeatureMembership":
        els[owner].setdefault("ownedFeature", []).append(ref(child))
    els[child]["owningRelationship"] = ref(m_key)
def typing(feat, typ_ref, typ_key=None):
    t = el(f"t:{feat}", "FeatureTyping", owner=feat,
           typedFeature=ref(feat), type=typ_ref, general=typ_ref, specific=ref(feat),
           source=[ref(feat)], target=[typ_ref])
    els[feat]["type"] = [typ_ref]
    els[feat].setdefault("ownedRelationship", []).append(ref(f"t:{feat}"))

el("Vehicle", "Package", "Vehicle")
for k, typ in [("Vehicle::Vehicle","PartDefinition"),("Vehicle::Engine","PartDefinition"),
               ("Vehicle::Wheel","PartDefinition"),("Vehicle::FuelPort","PortDefinition"),
               ("Vehicle::MassLimit","RequirementDefinition"),("Vehicle::myCar","PartUsage")]:
    el(k, typ, k.split("::")[-1], owner="Vehicle"); member("Vehicle", k)
typing("Vehicle::myCar", ref("Vehicle::Vehicle"))

def feature(owner, name, typ, typ_ref, **kw):
    k = f"{owner}::{name}"; el(k, typ, name, owner=owner, **kw)
    member(owner, k, "FeatureMembership"); typing(k, typ_ref)
feature("Vehicle::Vehicle", "mass", "AttributeUsage", REAL)
feature("Vehicle::Vehicle", "engine", "PartUsage", ref("Vehicle::Engine"))
feature("Vehicle::Vehicle", "wheels", "PartUsage", ref("Vehicle::Wheel"), multiplicityText="4")
feature("Vehicle::Vehicle", "fuelIn", "PortUsage", ref("Vehicle::FuelPort"))
feature("Vehicle::Engine", "power", "AttributeUsage", REAL)
feature("Vehicle::Engine", "fuelIn", "PortUsage", ref("Vehicle::FuelPort"))
feature("Vehicle::Wheel", "diameter", "AttributeUsage", REAL)
feature("Vehicle::MassLimit", "v", "ReferenceUsage", ref("Vehicle::Vehicle"), isSubject=True)
d = el("Vehicle::MassLimit::doc", "Documentation", owner="Vehicle::MassLimit",
       body="車両質量は 2000 kg 以下であること", annotatedElement=[ref("Vehicle::MassLimit")])
member("Vehicle::MassLimit", "Vehicle::MassLimit::doc")
json.dump(list(els.values()), open("sample/vehicle_api_response.json","w",encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(len(els), "elements")
