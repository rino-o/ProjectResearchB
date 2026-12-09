// ============================================================
// SysML v2 ナレッジグラフ用 Cypher 例（Neo4j Browser に貼って実行）
// ============================================================

// 1) どんな型の要素が何個あるか
MATCH (n:Resource) UNWIND labels(n) AS l
WITH l WHERE l <> 'Resource'
RETURN l AS type, count(*) AS cnt ORDER BY cnt DESC;

// 2) どんなリレーションがあるか
MATCH ()-[r]->() RETURN type(r) AS rel, count(*) AS cnt ORDER BY cnt DESC;

// 3) PartDefinition とその直下のメンバー（owner をたどる）
MATCH (d:PartDefinition)<-[:owner]-(m)
WHERE m.name IS NOT NULL
RETURN d.name AS definition, labels(m) AS kind, m.name AS member
ORDER BY definition;

// 4) パーツの使用（PartUsage）とその型（PartDefinition）
//    Feature の導出属性 type が入っていればそれを使う
MATCH (u:PartUsage)-[:type]->(d)
RETURN u.name AS usage, d.name AS typedBy;

//    type が無い実装向け：FeatureTyping 関係要素をたどる
MATCH (ft:FeatureTyping)-[:typedFeature]->(u), (ft)-[:type]->(d)
RETURN u.name AS feature, d.name AS typedBy;

// 5) 近道エッジを追加（分析しやすくする）
//    使用 -[:TYPED_BY]-> 定義
MATCH (ft:FeatureTyping)-[:typedFeature]->(u), (ft)-[:type]->(d)
MERGE (u)-[:TYPED_BY]->(d);
//    子 -[:PART_OF]-> 親（名前のある要素同士の所有）
MATCH (c:Resource)-[:owner]->(p:Resource)
WHERE c.name IS NOT NULL AND p.name IS NOT NULL
MERGE (c)-[:PART_OF]->(p);

// 6) 名前で検索して周辺 2 ホップを可視化
MATCH path = (n:Resource {name: 'Vehicle'})-[*1..2]-(m)
RETURN path LIMIT 200;

// 7) 要求（RequirementDefinition）と、その本文（doc）
MATCH (r:RequirementDefinition)<-[:owner|annotatedElement*1..2]-(d:Documentation)
RETURN r.name AS requirement, d.body AS text;
