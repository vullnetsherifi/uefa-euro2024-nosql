"""
nosql_comparison.py
-------------------
Krahason MongoDB me Redis dhe Cassandra
për use case-in e këtij projekti.
"""

comparison = {
    "MongoDB (E Zgjedhur)": {
        "lloji": "Document Store",
        "arsyeja": [
            "Të dhënat JSON të StatsBomb mapojnë direkt në dokumente MongoDB",
            "Schema fleksibël — çdo ndeshje mund të ketë struktura të ndryshme",
            "Aggregation Pipeline i fuqishëm për analiza komplekse",
            "Skalueshmëri horizontale e mirë",
            "Mbështetje e mirë për nested documents (ekipe brenda ndeshjes)"
        ],
        "avantazhe": "Queries komplekse, nested data, aggregations",
        "disavantazhe": "Më shumë hapësirë disk se Cassandra"
    },
    "Redis (Alternativa 1)": {
        "lloji": "Key-Value Store",
        "arsyeja_jo": [
            "Nuk mbështet queries komplekse si aggregation",
            "Të dhënat janë in-memory — 187,924 evente = shumë RAM",
            "Nuk ka schema — vështirë për analiza të strukturuara",
            "I përshtatshëm për caching, jo për analytics"
        ],
        "schema_alternative": """
        # Si do dukej në Redis:
        SET match:3835312 '{"home":"Spain","away":"Croatia","score":"3-0"}'
        SET player:3819 '{"name":"Yamal","goals":1,"shots":18}'
        # Problem: nuk mund të bësh GROUP BY, JOIN, aggregation
        """,
        "konkluzion": "I mirë për caching por jo për analytics të thellë"
    },
    "Cassandra (Alternativa 2)": {
        "lloji": "Column-Family Store",
        "arsyeja_jo": [
            "Schema e ngurtë — StatsBomb ka struktura të ndryshme për çdo event",
            "Nuk mbështet JOIN — query patterns duhet të dihen paraprakisht",
            "Overkill për 187,924 rekorde — Cassandra është për billions",
            "Nuk ka aggregation si MongoDB"
        ],
        "schema_alternative": """
        -- Si do dukej në Cassandra:
        CREATE TABLE events_by_match (
            match_id int,
            event_id uuid,
            event_type text,
            player_name text,
            minute int,
            PRIMARY KEY (match_id, event_id)
        );
        -- Problem: nuk mund të query-sh sipas player pa match_id
        """,
        "konkluzion": "I mirë për write-heavy workloads por jo për analytics"
    }
}

print("=" * 60)
print("   KRAHASIMI I NOSQL DATABAZAVE")
print("=" * 60)

for db_name, info in comparison.items():
    print(f"\n{'='*60}")
    print(f"  {db_name} — {info['lloji']}")
    print(f"{'='*60}")
    if "arsyeja" in info:
        print("  Pse u zgjodh:")
        for a in info["arsyeja"]:
            print(f"    ✅ {a}")
    if "arsyeja_jo" in info:
        print("  Pse NUK u zgjodh:")
        for a in info["arsyeja_jo"]:
            print(f"    ❌ {a}")
    if "schema_alternative" in info:
        print(f"  Schema alternative:{info['schema_alternative']}")
    if "konkluzion" in info:
        print(f"  Konkluzion: {info['konkluzion']}")

print("\n✅ Konkluzion Final: MongoDB është zgjedhja optimale")
print("   për këtë projekt për shkak të JSON compatibility,")
print("   aggregation pipeline, dhe nested document support.")