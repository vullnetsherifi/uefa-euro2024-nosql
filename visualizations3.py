import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from pymongo import MongoClient

client = MongoClient("mongodb+srv://vs31791_db_user:wJaTgw1KWjYKclK3@football-analytics.wzeuhrt.mongodb.net/?appName=football-analytics")
db = client["football_euro2024_v2"]

# ── 1. Scatter Plot — Goditje vs Gola ──
results = list(db.players.find(
    {"stats.total_shots": {"$gte": 3}},
    {"player_name": 1, "stats.total_shots": 1, "stats.total_goals": 1, "team.team_name": 1}
))
shots = [r["stats"]["total_shots"] for r in results]
goals = [r["stats"]["total_goals"] for r in results]
names = [r["player_name"].split()[0] for r in results]

plt.figure(figsize=(14, 8))
scatter = plt.scatter(shots, goals, c=goals, cmap='YlOrRd',
    s=[g*40+50 for g in goals], alpha=0.7, edgecolors='gray', linewidth=0.5)
plt.colorbar(scatter, label='Gola')

# Labels per lojtarët me shumë gola
for i, (s, g, n) in enumerate(zip(shots, goals, names)):
    if g >= 2:
        plt.annotate(n, (s, g), textcoords="offset points",
            xytext=(5, 5), fontsize=8, color='#333333')

z = np.polyfit(shots, goals, 1)
p = np.poly1d(z)
x_line = np.linspace(min(shots), max(shots), 100)
plt.plot(x_line, p(x_line), "b--", alpha=0.4, label='Trend line')

plt.title("Goditje vs Gola — UEFA Euro 2024", fontsize=14, fontweight='bold')
plt.xlabel("Goditje Totale")
plt.ylabel("Gola të Shënuar")
plt.legend()
plt.tight_layout()
plt.savefig("chart_scatter.png", dpi=150)
plt.show()
print("✅ chart_scatter.png u ruajt!")

# ── 2. Performance Score — Top 10 ──
results = list(db.players.find(
    {"stats.performance_score": {"$gt": 0}},
    sort=[("stats.performance_score", -1)]
).limit(10))
names = [r["player_name"].split()[0] + " " + r["player_name"].split()[-1] for r in results]
scores = [r["stats"]["performance_score"] for r in results]

colors = plt.cm.RdYlGn(np.linspace(0.4, 1.0, len(scores)))
plt.figure(figsize=(13, 7))
bars = plt.barh(names[::-1], scores[::-1], color=colors)
plt.title("🏆 Performance Score — Top 10 Lojtarë — UEFA Euro 2024",
    fontsize=13, fontweight='bold')
plt.xlabel("Performance Score")
for bar, val in zip(bars, scores[::-1]):
    plt.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
        f"{val}", va='center', fontsize=9, fontweight='bold')
plt.tight_layout()
plt.savefig("chart_performance.png", dpi=150)
plt.show()
print("✅ chart_performance.png u ruajt!")

# ── 3. Portieri me me shume pritje ──
results = list(db.players.find(
    {"stats.goalkeeper_saves": {"$gt": 0}},
    sort=[("stats.goalkeeper_saves", -1)]
).limit(10))
names = [r["player_name"].split()[0] + " " + r["player_name"].split()[-1] for r in results]
saves = [r["stats"]["goalkeeper_saves"] for r in results]

plt.figure(figsize=(13, 7))
bars = plt.bar(names, saves, color='steelblue', edgecolor='navy', linewidth=0.8)
plt.title("🧤 Portierët me Më Shumë Pritje — UEFA Euro 2024",
    fontsize=13, fontweight='bold')
plt.xlabel("Portieri")
plt.ylabel("Pritje")
plt.xticks(rotation=45, ha='right')
for bar, val in zip(bars, saves):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
        str(val), ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig("chart_goalkeepers.png", dpi=150)
plt.show()
print("✅ chart_goalkeepers.png u ruajt!")

# ── 4. Clean Sheets ──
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
cs_sorted = sorted([(t, c) for t, c in cs_dict.items() if c > 0],
    key=lambda x: x[1], reverse=True)[:10]
teams_cs = [x[0] for x in cs_sorted]
counts_cs = [x[1] for x in cs_sorted]

plt.figure(figsize=(13, 7))
bars = plt.bar(teams_cs, counts_cs, color='mediumseagreen', edgecolor='darkgreen', linewidth=0.8)
plt.title("🛡️ Clean Sheets sipas Ekipit — UEFA Euro 2024",
    fontsize=13, fontweight='bold')
plt.xlabel("Ekipi")
plt.ylabel("Clean Sheets")
plt.xticks(rotation=45, ha='right')
for bar, val in zip(bars, counts_cs):
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
        str(val), ha='center', fontweight='bold')
plt.tight_layout()
plt.savefig("chart_cleansheets.png", dpi=150)
plt.show()
print("✅ chart_cleansheets.png u ruajt!")

# ── 5. Shots on Target vs Total Shots ──
pipeline = [
    {"$group": {
        "_id": "$team.team_name",
        "sot": {"$sum": "$stats.shots_on_target"},
        "total": {"$sum": "$stats.total_shots"}
    }},
    {"$match": {"total": {"$gt": 0}}},
    {"$sort": {"total": -1}},
    {"$limit": 12}
]
results = list(db.players.aggregate(pipeline))
teams_s = [r["_id"] for r in results]
total_s = [r["total"] for r in results]
sot_s = [r["sot"] for r in results]

x = np.arange(len(teams_s))
width = 0.35
plt.figure(figsize=(14, 7))
bars1 = plt.bar(x - width/2, total_s, width, label='Total Goditje', color='#4472C4')
bars2 = plt.bar(x + width/2, sot_s, width, label='Shots on Target', color='#ED7D31')
plt.title("🎯 Total Goditje vs Shots on Target — UEFA Euro 2024",
    fontsize=13, fontweight='bold')
plt.xticks(x, teams_s, rotation=45, ha='right')
plt.ylabel("Goditje")
plt.legend()
for bar in bars1:
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
        str(int(bar.get_height())), ha='center', fontsize=8)
for bar in bars2:
    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
        str(int(bar.get_height())), ha='center', fontsize=8)
plt.tight_layout()
plt.savefig("chart_shots_on_target.png", dpi=150)
plt.show()
print("✅ chart_shots_on_target.png u ruajt!")

print("\n🎉 Të gjitha grafikët e rinj u ruajtën!")