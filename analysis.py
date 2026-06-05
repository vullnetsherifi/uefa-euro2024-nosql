from pymongo import MongoClient

client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024_v2"]

# ── 1. Gola sipas ekipit (nga matches) ──
print("\n⚽ GOLA SIPAS EKIPIT:")
pipeline = [
    {"$project": {
        "home_team": "$home_team.team_name",
        "away_team": "$away_team.team_name",
        "home_goals": "$home_team.score",
        "away_goals": "$away_team.score"
    }},
    {"$facet": {
        "home": [{"$group": {"_id": "$home_team", "gola": {"$sum": "$home_goals"}}}],
        "away": [{"$group": {"_id": "$away_team", "gola": {"$sum": "$away_goals"}}}]
    }}
]
res = list(db.matches.aggregate(pipeline))[0]
goals_dict = {}
for r in res["home"] + res["away"]:
    goals_dict[r["_id"]] = goals_dict.get(r["_id"], 0) + r["gola"]
for team, g in sorted(goals_dict.items(), key=lambda x: x[1], reverse=True)[:10]:
    print(f"  {team}: {g} gola")

# ── 2. Lojtari me me shume gola ──
print("\n🥇 LOJTARI ME ME SHUME GOLA:")
result = db.players.find_one(
    {"stats.total_goals": {"$gt": 0}},
    sort=[("stats.total_goals", -1)]
)
print(f"  {result['player_name']} ({result['team']['team_name']}): {result['stats']['total_goals']} gola")

# ── 3. Lojtaret me 1 gol (nga ata qe kane goditur shume) ──
print("\n📉 LOJTARET ME 1 GOL (nga ata qe kane goditur):")
results = list(db.players.find(
    {"stats.total_goals": 1, "stats.total_shots": {"$gt": 3}},
    sort=[("stats.total_shots", -1)]
).limit(5))
for r in results:
    print(f"  {r['player_name']}: {r['stats']['total_goals']} gol nga {r['stats']['total_shots']} goditje")

# ── 4. Performance Score — lojtarët e fushës (jo portierë) ──
print("\n🏆 TOP 10 PERFORMANCE SCORE (lojtarë fushe):")
results = list(db.players.find(
    {
        "stats.performance_score": {"$gt": 0},
        "stats.goalkeeper_saves": {"$lt": 3}  # filtro portierët
    },
    sort=[("stats.performance_score", -1)]
).limit(10))
for r in results:
    print(f"  {r['player_name']} ({r['team']['team_name']}): {r['stats']['performance_score']}")

print("\n🧤 TOP 5 PERFORMANCE SCORE (portierë):")
results = list(db.players.find(
    {"stats.goalkeeper_saves": {"$gte": 3}},
    sort=[("stats.performance_score", -1)]
).limit(5))
for r in results:
    print(f"  {r['player_name']} ({r['team']['team_name']}): {r['stats']['performance_score']}")

# ── 5. Portieri me me shume pritje (nga events direkt) ──
print("\n🧤 PORTIERI ME ME SHUME PRITJE:")
import json, os
saves_dict = {}
base = "open-data/data"
with open(f"{base}/matches/55/282.json", encoding="utf-8") as f:
    matches = json.load(f)
for m in matches:
    mid = m["match_id"]
    fpath = f"{base}/events/{mid}.json"
    if not os.path.exists(fpath):
        continue
    with open(fpath, encoding="utf-8") as f:
        evs = json.load(f)
    for e in evs:
        if e["type"]["name"] == "Goal Keeper":
            gk = e.get("goalkeeper", {})
            outcome = gk.get("outcome", {}).get("name", "")
            if outcome in ["Saved", "Saved To Post", "No Touch", "Touched Out", "Success In Play", "Success Out"]:
                player = e.get("player", {}).get("name", "Unknown")
                team = e.get("team", {}).get("name", "")
                key = f"{player}|{team}"
                saves_dict[key] = saves_dict.get(key, 0) + 1
for key, saves in sorted(saves_dict.items(), key=lambda x: x[1], reverse=True)[:10]:
    player, team = key.split("|")
    print(f"  {player} ({team}): {saves} pritje")

# ── 6. Clean Sheets ──
print("\n🛡️ EKIPET ME ME SHUME CLEAN SHEETS:")
pipeline = [
    {"$project": {
        "home_team_name": "$home_team.team_name",
        "away_team_name": "$away_team.team_name",
        "home_clean": {"$cond": [{"$eq": ["$away_team.score", 0]}, 1, 0]},
        "away_clean": {"$cond": [{"$eq": ["$home_team.score", 0]}, 1, 0]}
    }},
    {"$facet": {
        "home": [{"$group": {"_id": "$home_team_name", "cs": {"$sum": "$home_clean"}}}],
        "away": [{"$group": {"_id": "$away_team_name", "cs": {"$sum": "$away_clean"}}}]
    }}
]
res = list(db.matches.aggregate(pipeline))[0]
cs_dict = {}
for r in res["home"] + res["away"]:
    cs_dict[r["_id"]] = cs_dict.get(r["_id"], 0) + r["cs"]
for team, cs in sorted(cs_dict.items(), key=lambda x: x[1], reverse=True)[:10]:
    if cs > 0:
        print(f"  {team}: {cs} clean sheets")

# ── 7. Pasonet e sakta (direkt nga JSON) ──
print("\n🎯 PASONET E SAKTA - TOP 10:")
import json, os
pass_dict = {}
base = "open-data/data"
with open(f"{base}/matches/55/282.json", encoding="utf-8") as f:
    matches = json.load(f)
for m in matches:
    mid = m["match_id"]
    fpath = f"{base}/events/{mid}.json"
    if not os.path.exists(fpath):
        continue
    with open(fpath, encoding="utf-8") as f:
        evs = json.load(f)
    for e in evs:
        if e["type"]["name"] == "Pass":
            player = e.get("player", {}).get("name", "")
            if not player:
                continue
            if player not in pass_dict:
                pass_dict[player] = {"total": 0, "accurate": 0}
            pass_dict[player]["total"] += 1
            # Pasim i saktë = nuk ka outcome (outcome mungon ose është None)
            outcome = e.get("pass", {}).get("outcome", None)
            if outcome is None:
                pass_dict[player]["accurate"] += 1

# Filtro lojtarët me >= 50 pasime
filtered = {k: v for k, v in pass_dict.items() if v["total"] >= 50}
sorted_pass = sorted(filtered.items(), key=lambda x: x[1]["accurate"], reverse=True)[:10]
for player, stats in sorted_pass:
    pct = round((stats["accurate"] / stats["total"]) * 100, 1)
    print(f"  {player}: {stats['accurate']}/{stats['total']} ({pct}%)")

# ── 8. Ndeshjet me me shume gola ──
print("\n🔥 NDESHJET ME ME SHUME GOLA:")
results = list(db.matches.find(
    {}, sort=[("total_goals", -1)]
).limit(5))
for r in results:
    print(f"  {r['home_team']['team_name']} {r['home_team']['score']}-{r['away_team']['score']} {r['away_team']['team_name']} — {r['total_goals']} gola")

# ── 9. Shots on Target sipas ekipit ──
print("\n🎯 SHOTS ON TARGET SIPAS EKIPIT:")
pipeline = [
    {"$group": {
        "_id": "$team.team_name",
        "sot": {"$sum": "$stats.shots_on_target"},
        "total": {"$sum": "$stats.total_shots"}
    }},
    {"$match": {"total": {"$gt": 0}}},
    {"$sort": {"sot": -1}},
    {"$limit": 10}
]
for r in db.players.aggregate(pipeline):
    print(f"  {r['_id']}: {r['sot']} shots on target / {r['total']} total")

# ── 10. Kartonat per ndeshje ──
print("\n🟨 KARTONAT PER NDESHJE (top 5):")
results = list(db.matches.find(
    {}, sort=[("cards_in_match", -1)]
).limit(5))
for r in results:
    print(f"  {r['home_team']['team_name']} vs {r['away_team']['team_name']}: {r['cards_in_match']} kartona")