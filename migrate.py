import json
import os
from pymongo import MongoClient

# Lidhja me MongoDB
client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024"]

# Rruga e dataset-it
BASE_PATH = "open-data/data"

# ── 1. MATCHES ──
print("Duke futur ndeshjet...")
matches_path = os.path.join(BASE_PATH, "matches", "55", "282.json")
with open(matches_path, encoding="utf-8") as f:
    matches = json.load(f)
db.matches.drop()
db.matches.insert_many(matches)
print(f"✅ {len(matches)} ndeshje u futën!")

# ── 2. LINEUPS ──
print("Duke futur formacionet...")
db.lineups.drop()
count = 0
lineups_path = os.path.join(BASE_PATH, "lineups")
for match in matches:
    mid = match["match_id"]
    fpath = os.path.join(lineups_path, f"{mid}.json")
    if os.path.exists(fpath):
        with open(fpath, encoding="utf-8") as f:
            lineup = json.load(f)
        db.lineups.insert_one({"match_id": mid, "lineups": lineup})
        count += 1
print(f"✅ {count} formacione u futën!")

# ── 3. EVENTS ──
print("Duke futur eventet (kjo merr pak minuta)...")
db.events.drop()
count = 0
events_path = os.path.join(BASE_PATH, "events")
for match in matches:
    mid = match["match_id"]
    fpath = os.path.join(events_path, f"{mid}.json")
    if os.path.exists(fpath):
        with open(fpath, encoding="utf-8") as f:
            events = json.load(f)
        for e in events:
            e["match_id"] = mid
        db.events.insert_many(events)
        count += len(events)
print(f"✅ {count} evente u futën!")

print("\n🎉 Migrimi u kompletua me sukses!")
print(f"Koleksionet në MongoDB:")
print(f"  - matches : {db.matches.count_documents({})} dokumente")
print(f"  - lineups : {db.lineups.count_documents({})} dokumente")
print(f"  - events  : {db.events.count_documents({})} dokumente")