# 同じ関係（prb:unchanged）を自動で付けた結果（3月版 → 11月版）

2026/12/17。`sysml2kg/link_unchanged.py` で、3月版（抽象）と11月版（具体）の部品・要求のうち「同じ」ものを結んだ。

## 基準（基準②、2026/12/17 に決定）

次の2つがどちらも同じなら「同じ」と見なす。
1. 名前の道：見る範囲の一番上より下の、親子の名前を順につないだもの（例：`rearAxleAssembly::rearAxle`）
2. 型：その要素の型（`part def`・`requirement def`）の名前

「同じ」は「同じ部品・要求を指している」という意味で、中身（子どもの部品など）がまったく同じとは限らない（2026/12/17 に決定。例：`vehicle_b` は中に部品が4個増えたが同じ関係）。

矢印の向きは、詳細化関係（具体 to 抽象）にそろえて「具体 → 抽象」：`<11月版の要素> prb:unchanged <3月版の要素> .`

## 入力と見る範囲

| | 抽象（3月版） | 具体（11月版） |
| --- | --- | --- |
| JSON | `results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json` | `results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json` |
| 部品の範囲 | `VehicleModel::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b` | `sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b` |
| 要求の範囲 | `VehicleModel::VehicleConfigurations::VehicleConfiguration_b::Requirements::vehicle_b_SpecificationContext` | `sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::Requirements` |

- 3月版の部品ツリーにある `vehicle_a` は `sysml_input` に入っていないので、範囲の外にした
- 11月版の `DiscreteInteractions`・`MissionContext` の中の部品（`vehicle_b` の写し）も範囲の外

コマンド：

```
python sysml2kg/link_unchanged.py ^
  --abstract results/2026-12-16_vehicle20210322_syson/vehicle20210322_syson_elements.json ^
  --concrete results/2026-12-17_vehicle202111_syson/vehicle202111_syson_elements.json ^
  --part-scope "VehicleModel::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::PartsTree::vehicle_b" ^
  --req-scope "VehicleModel::VehicleConfigurations::VehicleConfiguration_b::Requirements::vehicle_b_SpecificationContext=sfriedenthal_VehicleModel_1_simplified::VehicleConfigurations::VehicleConfiguration_b::Requirements" ^
  --out-ttl results/2026-12-17_unchanged_202103_202111/unchanged.ttl ^
  --out-csv results/2026-12-17_unchanged_202103_202111/unchanged.csv
```

## 結果

| | 3月版 | 11月版 | 同じ（結んだ） | 3月版にだけある | 11月版にだけある | 型が違う |
| --- | --- | --- | --- | --- | --- | --- |
| 部品 | 18 | 31 | 18 | 0 | 13 | 0 |
| 要求 | 8 | 8 | 6 | 2 | 2 | 0 |

- `unchanged.ttl`：矢印 24本（24トリプル）
- `unchanged.csv`：全要素の一覧。`status` が `same` 以外のものが、詳細化関係・導出関係の候補の表の材料になる
- `rearAxle` は3月版・11月版どちらも型がない（`part rearAxle { ... }`）。型が「ない」どうしも同じと見なした

**結ばれなかったもの**
- 11月版にだけある部品（13）：`starterMotor`、`engine::alternator`、`vehicleSoftware::vehicleController::cruiseController`、`speedSensor`、`bodyAssy`（と `body`・`bumper`・`keylessEntry`）、`interior`（と `alarm`・`seatBelt`・`frontSeat`・`driverAirBag`）
- 名前が変わった要求（2組）：`engineSpecification::torqueGeneration` → `torqueGenerationRequirement`（型は同じ）、`drivePowerInterface` → `drivePowerOutputRequirement`（型も変わった）

## 注意

- 要素の住所（IRI）は `fetch_sysml.py` と同じ `https://example.org/sysml/element/` ＋ SysON の要素 ID。SysON に取り込み直すと ID が変わるので、この TTL は上の2つの JSON とだけ組み合わせて使える
