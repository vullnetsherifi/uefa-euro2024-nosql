import matplotlib.pyplot as plt
from pymongo import MongoClient

client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024"]

# ── 1. Gola sipas ekipit ──
pipeline = [
    {"$match": {"type.name": "Shot", "shot.outcome.name": "Goal"}},
    {"$group": {"_id": "$team.name", "gola": {"$sum": 1}}},
    {"$sort": {"gola": -1}},
    {"$limit": 10}
]
results = list(db.events.aggregate(pipeline))
ekipet = [r["_id"] for r in results]
gola = [r["gola"] for r in results]

plt.figure(figsize=(12, 6))
bars = plt.bar(ekipet, gola, color="royalblue")
plt.title("⚽ Gola sipas Ekipit — UEFA Euro 2024", fontsize=14, fontweight="bold")
plt.xlabel("Ekipi")
plt.ylabel("Gola")
plt.xticks(rotation=45, ha="right")
for bar, val in zip(bars, gola):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, str(val), ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("chart_gola.png", dpi=150)
plt.show()
print("✅ chart_gola.png u ruajt!")

# ── 2. Lojtaret me me shume goditje ──
pipeline = [
    {"$match": {"type.name": "Shot"}},
    {"$group": {"_id": "$player.name", "goditje": {"$sum": 1}}},
    {"$sort": {"goditje": -1}},
    {"$limit": 10}
]
results = list(db.events.aggregate(pipeline))
lojtaret = [r["_id"].split()[0] for r in results]
goditje = [r["goditje"] for r in results]

plt.figure(figsize=(12, 6))
bars = plt.bar(lojtaret, goditje, color="darkorange")
plt.title("🎯 Lojtarët me Më Shumë Goditje — UEFA Euro 2024", fontsize=14, fontweight="bold")
plt.xlabel("Lojtari")
plt.ylabel("Goditje")
plt.xticks(rotation=45, ha="right")
for bar, val in zip(bars, goditje):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2, str(val), ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("chart_goditje.png", dpi=150)
plt.show()
print("✅ chart_goditje.png u ruajt!")

# ── 3. Pasonet sipas ekipit ──
pipeline = [
    {"$match": {"type.name": "Pass"}},
    {"$group": {"_id": "$team.name", "pason": {"$sum": 1}}},
    {"$sort": {"pason": -1}},
    {"$limit": 10}
]
results = list(db.events.aggregate(pipeline))
ekipet = [r["_id"] for r in results]
pason = [r["pason"] for r in results]

plt.figure(figsize=(12, 6))
bars = plt.bar(ekipet, pason, color="green")
plt.title("🔄 Pasonet sipas Ekipit — UEFA Euro 2024", fontsize=14, fontweight="bold")
plt.xlabel("Ekipi")
plt.ylabel("Pason")
plt.xticks(rotation=45, ha="right")
for bar, val in zip(bars, pason):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50, str(val), ha="center", fontweight="bold")
plt.tight_layout()
plt.savefig("chart_pason.png", dpi=150)
plt.show()
print("✅ chart_pason.png u ruajt!")

# ── 4. Kartonat ──
pipeline = [
    {"$match": {"type.name": "Bad Behaviour"}},
    {"$group": {"_id": "$bad_behaviour.card.name", "count": {"$sum": 1}}}
]
results = list(db.events.aggregate(pipeline))
llojet = [r["_id"] for r in results]
counts = [r["count"] for r in results]

plt.figure(figsize=(6, 6))
plt.pie(counts, labels=llojet, autopct="%1.1f%%", colors=["yellow", "red"], startangle=90)
plt.title("🟨 Kartonat — UEFA Euro 2024", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig("chart_kartonat.png", dpi=150)
plt.show()
print("✅ chart_kartonat.png u ruajt!")

print("\n🎉 Të gjitha grafikët u ruajtën!")