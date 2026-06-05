from pymongo import MongoClient

client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024"]

# ── 1. Efikasiteti i goditjeve (gola/goditje %) ──
print("\n🎯 EFIKASITETI I GODITJEVE:")
goditje = list(db.events.aggregate([
    {"$match": {"type.name": "Shot"}},
    {"$group": {"_id": "$team.name", "goditje": {"$sum": 1}}}
]))
gola = list(db.events.aggregate([
    {"$match": {"type.name": "Shot", "shot.outcome.name": "Goal"}},
    {"$group": {"_id": "$team.name", "gola": {"$sum": 1}}}
]))
gola_dict = {r["_id"]: r["gola"] for r in gola}
rezultate = []
for r in goditje:
    ekip = r["_id"]
    g = gola_dict.get(ekip, 0)
    efi = round((g / r["goditje"]) * 100, 1)
    rezultate.append((ekip, r["goditje"], g, efi))
rezultate.sort(key=lambda x: x[3], reverse=True)
for ekip, god, gol, efi in rezultate[:10]:
    print(f"  {ekip}: {gol}/{god} goditje = {efi}%")

# ── 2. Minutat kur shënohen më shumë gola ──
print("\n⏱️ GOLA SIPAS MINUTËS (grupuar):")
pipeline = [
    {"$match": {"type.name": "Shot", "shot.outcome.name": "Goal"}},
    {"$bucket": {
        "groupBy": "$minute",
        "boundaries": [0, 15, 30, 45, 60, 75, 90, 120],
        "default": "Extra",
        "output": {"gola": {"$sum": 1}}
    }}
]
for r in db.events.aggregate(pipeline):
    print(f"  Minuta {r['_id']}-{r['_id']+15 if isinstance(r['_id'], int) else ''}: {r['gola']} gola")

# ── 3. Driblinget sipas lojtarit ──
print("\n🏃 DRIBLINGET E SUKSESSHME:")
pipeline = [
    {"$match": {"type.name": "Dribble", "dribble.outcome.name": "Complete"}},
    {"$group": {"_id": "$player.name", "driblings": {"$sum": 1}}},
    {"$sort": {"driblings": -1}},
    {"$limit": 10}
]
for r in db.events.aggregate(pipeline):
    print(f"  {r['_id']}: {r['driblings']} driblings")

# ── 4. Faullot sipas ekipit ──
print("\n🤚 FAULLOT SIPAS EKIPIT:")
pipeline = [
    {"$match": {"type.name": "Foul Committed"}},
    {"$group": {"_id": "$team.name", "faullo": {"$sum": 1}}},
    {"$sort": {"faullo": -1}},
    {"$limit": 10}
]
for r in db.events.aggregate(pipeline):
    print(f"  {r['_id']}: {r['faullo']} faullo")

# ── 5. Posedimi i topit ──
print("\n⚽ POSEDIMI I TOPIT (% e eventeve):")
total = db.events.count_documents({})
pipeline = [
    {"$group": {"_id": "$team.name", "evente": {"$sum": 1}}},
    {"$sort": {"evente": -1}},
    {"$limit": 10}
]
for r in db.events.aggregate(pipeline):
    pct = round((r["evente"] / total) * 100, 1)
    print(f"  {r['_id']}: {pct}%")

# ── 6. Kartonat sipas ekipit ──
print("\n🟨 KARTONAT SIPAS EKIPIT:")
pipeline = [
    {"$match": {"type.name": "Bad Behaviour"}},
    {"$group": {"_id": "$team.name", "karton": {"$sum": 1}}},
    {"$sort": {"karton": -1}},
    {"$limit": 10}
]
for r in db.events.aggregate(pipeline):
    print(f"  {r['_id']}: {r['karton']} kartona")

# ── 7. Korrnierat sipas ekipit ──
print("\n🚩 KORRNIERAT SIPAS EKIPIT:")
pipeline = [
    {"$match": {"type.name": "Corner"}},
    {"$group": {"_id": "$team.name", "korniera": {"$sum": 1}}},
    {"$sort": {"korniera": -1}},
    {"$limit": 10}
]
for r in db.events.aggregate(pipeline):
    print(f"  {r['_id']}: {r['korniera']} korniera")

# ── 8. Ndeshjet me me shume karton ──
print("\n📋 NDESHJET ME MË SHUMË KARTONË:")
pipeline = [
    {"$match": {"type.name": "Bad Behaviour"}},
    {"$group": {"_id": "$match_id", "karton": {"$sum": 1}}},
    {"$sort": {"karton": -1}},
    {"$limit": 5}
]
for r in db.events.aggregate(pipeline):
    match = db.matches.find_one({"match_id": r["_id"]})
    if match:
        home = match["home_team"]["home_team_name"]
        away = match["away_team"]["away_team_name"]
        print(f"  {home} vs {away}: {r['karton']} kartona")