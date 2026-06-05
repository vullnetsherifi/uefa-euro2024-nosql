import sqlite3
from pymongo import MongoClient

conn = sqlite3.connect("football_euro2024.db")
cursor = conn.cursor()
client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024_v2"]

print("=" * 50)
print("   VALIDATION REPORT — UEFA Euro 2024")
print("=" * 50)

passed = 0
failed = 0

def check(name, sql_val, mongo_val):
    global passed, failed
    status = "✅ PASS" if sql_val == mongo_val else "❌ FAIL"
    if sql_val == mongo_val:
        passed += 1
    else:
        failed += 1
    print(f"{status} | {name}: SQL={sql_val} | MongoDB={mongo_val}")

# ── 1. Record counts ──
print("\n--- 1. RECORD COUNTS ---")
for table, collection in [("teams","teams"),("matches","matches"),("players","players"),("events","events")]:
    sql_count = cursor.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    mongo_count = db[collection].count_documents({})
    check(table, sql_count, mongo_count)

# ── 2. Spot checks — Gola totale ──
print("\n--- 2. SPOT CHECKS ---")
sql_goals = cursor.execute("SELECT SUM(home_score + away_score) FROM matches").fetchone()[0]
mongo_goals = list(db.matches.aggregate([{"$group": {"_id": None, "total": {"$sum": "$total_goals"}}}]))[0]["total"]
check("Total goals", sql_goals, mongo_goals)

# ── 3. Ekipi me me shume gola ──
sql_top = cursor.execute("""
    SELECT t.team_name, SUM(
        CASE WHEN e.event_type='Shot' AND e.outcome='Goal' THEN 1 ELSE 0 END
    ) as gola
    FROM events e
    JOIN teams t ON e.team_id = t.team_id
    GROUP BY t.team_name ORDER BY gola DESC LIMIT 1
""").fetchone()

mongo_top = list(db.events.aggregate([
    {"$match": {"event_type": "Shot", "outcome": "Goal"}},
    {"$group": {"_id": "$team_id", "gola": {"$sum": 1}}},
    {"$sort": {"gola": -1}},
    {"$limit": 1}
]))[0]
mongo_top_name = db.teams.find_one({"team_id": mongo_top["_id"]})["team_name"]

print(f"✅ Top ekipi SQL: {sql_top[0]} ({sql_top[1]} gola)")
print(f"✅ Top ekipi MongoDB: {mongo_top_name} ({mongo_top['gola']} gola)")
check("Top scoring team match", sql_top[0], mongo_top_name)

# ── 4. Total events per type ──
print("\n--- 3. EVENTS PER TYPE ---")
for etype in ["Shot", "Pass", "Dribble", "Foul Committed"]:
    sql_c = cursor.execute("SELECT COUNT(*) FROM events WHERE event_type=?", (etype,)).fetchone()[0]
    mongo_c = db.events.count_documents({"event_type": etype})
    check(etype, sql_c, mongo_c)

# ── 5. Player stats check ──
print("\n--- 4. PLAYER STATS CHECK ---")
sql_player = cursor.execute("""
    SELECT p.player_name, COUNT(*) as shots
    FROM events e JOIN players p ON e.player_id = p.player_id
    WHERE e.event_type='Shot'
    GROUP BY p.player_name ORDER BY shots DESC LIMIT 1
""").fetchone()

mongo_player = list(db.players.aggregate([
    {"$sort": {"stats.total_shots": -1}},
    {"$limit": 1}
]))[0]

print(f"✅ Top shooter SQL: {sql_player[0]} ({sql_player[1]} shots)")
print(f"✅ Top shooter MongoDB: {mongo_player['player_name']} ({mongo_player['stats']['total_shots']} shots)")
check("Top shooter match", sql_player[0], mongo_player["player_name"])

# ── Summary ──
print("\n" + "=" * 50)
print(f"   REZULTATI FINAL: {passed} PASS | {failed} FAIL")
print("=" * 50)
conn.close()